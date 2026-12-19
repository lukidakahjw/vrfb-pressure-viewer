"""Extract pressure, speed and flow-dead-zone masks directly from index.html.
Python 3.9 or later. No dependencies, no remote reads, no JavaScript execution.
"""
import argparse
import base64
import csv
import gzip
import json
import zlib
from pathlib import Path

NX, NY = 501, 2501
N = NX * NY
CASES = {"A0": "O0", "A1": "O1", "B0": "N0", "B1": "N1"}
HTML = Path(__file__).resolve().with_name("index.html")


def read_data(html=HTML):
    """Return the four compressed planesets, indexed by public case name."""
    text = Path(html).read_text(encoding="utf-8")
    start = text.index(",DATA=") + len(",DATA=")
    obj, _ = json.JSONDecoder().raw_decode(text[start:])
    return {name: obj[key] for name, key in CASES.items()}


def decode(payload):
    """Decode five byte planes without evaluating the document."""
    compressed = base64.b64decode(payload, validate=True)
    stream = zlib.decompressobj()
    data = stream.decompress(compressed, N * 5 + 1)
    if len(data) != N * 5 or not stream.eof or stream.unused_data:
        raise ValueError("Invalid field size or compressed stream")
    return tuple(memoryview(data)[i*N:(i+1)*N] for i in range(5))


def point(planes, ix, iy):
    """Return (x_mm, y_mm, p_Pa, speed_mm_s, material, deadzone)."""
    if not (0 <= ix < NX and 0 <= iy < NY):
        raise IndexError("Grid index outside the 501 by 2501 field")
    a, b, c, d, e = planes
    i = iy * NX + ix
    p = a[i] | (b[i] << 8) | (c[i] << 16)
    v = d[i] | ((e[i] & 127) << 8)
    x, y = (7250 + ix) / 500, iy / 500
    if p < 2:
        return x, y, None, None, ("solid", "missing")[p], None
    return x, y, p / 10000, v / 10000, "fluid", e[i] >> 7


def rows(planes):
    for iy in range(NY):
        for ix in range(NX):
            yield point(planes, ix, iy)


def export(data, case, directory, plain=False):
    planes = decode(data[case])
    path = directory / (case + (".csv" if plain else ".csv.gz"))
    # Exclusive creation keeps existing exports intact.
    writer = open if plain else gzip.open
    options = {} if plain else {"compresslevel": 3}
    with writer(path, "xt", encoding="utf-8-sig", newline="", **options) as f:
        out = csv.writer(f)
        out.writerow(("x_mm", "y_mm", "p_Pa", "speed_mm_s", "material", "deadzone"))
        out.writerows(rows(planes))
    print(f"{path.name}    {N:,} points")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=[*CASES, "all"], default="all")
    parser.add_argument("--out", type=Path, default=Path("fields"))
    parser.add_argument("--html", type=Path, default=HTML)
    parser.add_argument("--plain", action="store_true", help="Use uncompressed CSV")
    args = parser.parse_args()
    data = read_data(args.html)
    args.out.mkdir(exist_ok=True, parents=True)
    for case in (CASES if args.case == "all" else [args.case]):
        export(data, case, args.out, args.plain)


if __name__ == "__main__":
    main()
