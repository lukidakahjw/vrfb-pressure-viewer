"""Extract local COMSOL u, v, speed and labels from velocity.html.
Python >= 3.9. No third-party dependencies. No network or JavaScript execution.
"""
import argparse
import base64
import csv
import gzip
import json
import math
import zlib
from pathlib import Path

NX, NY = 501, 2501
N = NX * NY
CASES = {"A0": "O0", "A1": "O1", "B0": "N0", "B1": "N1"}
HTML = Path(__file__).resolve().with_name("velocity.html")
COLUMNS = ("x_mm", "y_mm", "u_mm_s", "v_mm_s", "speed_mm_s", "material", "deadzone")


def read_data(html=HTML):
    """Read the four compressed payloads without executing HTML."""
    text = Path(html).read_text(encoding="utf-8")
    tag = ",FLOW_DATA="
    start = text.index(tag) + len(tag)
    obj, _ = json.JSONDecoder().raw_decode(text[start:])
    return {name: obj[key] for name, key in CASES.items()}


def decode(payload):
    """Return four byte planes for two int16 components and one flag plane."""
    compressed = base64.b64decode(payload, validate=True)
    stream = zlib.decompressobj()
    data = stream.decompress(compressed, N * 5 + 1)
    if len(data) != N * 5 or not stream.eof or stream.unused_data:
        raise ValueError("Invalid velocity data or compressed stream")
    return tuple(memoryview(data)[i*N:(i+1)*N] for i in range(5))


def point(planes, ix, iy):
    """Read x, y, signed u, signed v, scalar speed, material and dead-zone flag."""
    if not (0 <= ix < NX and 0 <= iy < NY):
        raise IndexError("Grid index outside 501 by 2501")
    a, b, c, d, flags = planes
    i = iy * NX + ix
    x, y = (7250 + ix) / 500, iy / 500
    tag = flags[i]
    if tag < 2:
        return x, y, None, None, None, ("solid", "missing")[tag], None
    if tag > 7:
        raise ValueError("Invalid material code")
    u = int(a[i]) + 256 * int(b[i])
    v = int(c[i]) + 256 * int(d[i])
    if u >= 32768:
        u -= 65536
    if v >= 32768:
        v -= 65536
    dead = int(tag >= 5)
    # The norm was rounded independently from the components. Restore that
    # original rounded speed with the stored single-step rounding correction.
    speed = round(math.hypot(u, v)) + tag - 3 - 3 * dead
    return x, y, u / 10000, v / 10000, speed / 10000, "fluid", dead


def rows(planes, pressure=None):
    """Yield grid rows with optional matched pressure from the pressure viewer."""
    if pressure is not None:
        import read_fields
    for iy in range(NY):
        for ix in range(NX):
            row = point(planes, ix, iy)
            if pressure is not None:
                ref = read_fields.point(pressure, ix, iy)
                if ref[:2] != row[:2] or ref[3:] != row[4:]:
                    raise ValueError(f"Pressure and velocity differ at grid index ({ix}, {iy})")
                row += (ref[2],)
            yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=[*CASES, "all"], default="all")
    parser.add_argument("--out", type=Path, default=Path("velocity_fields"))
    parser.add_argument("--html", type=Path, default=HTML)
    parser.add_argument("--plain", action="store_true", help="Write uncompressed CSV")
    parser.add_argument("--pressure", action="store_true", help="Append pressure from index.html alongside velocity.html")
    args = parser.parse_args()
    data = read_data(args.html)
    args.out.mkdir(exist_ok=True, parents=True)
    columns = COLUMNS
    if args.pressure:
        import read_fields
        pres = read_fields.read_data(args.html.with_name("index.html"))
        columns += ("p_Pa",)
    for case in (CASES if args.case == "all" else [args.case]):
        pressure = read_fields.decode(pres[case]) if args.pressure else None
        target = args.out / (case + (".csv" if args.plain else ".csv.gz"))
        write = open if args.plain else gzip.open
        opts = {} if args.plain else {"compresslevel": 3}
        with write(target, "xt", encoding="utf-8-sig", newline="", **opts) as f:
            out = csv.writer(f)
            out.writerow(columns)
            out.writerows(rows(decode(data[case]), pressure))
        print(f"{target.name}    {N:,} points")


if __name__ == "__main__":
    main()
