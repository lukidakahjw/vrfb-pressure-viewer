# 液流电池电极孔隙压力场与速度场

在相同坐标比较模型 A、B 各自开孔前后的压力、速度和流动死区。压力场与速度场网页支持有孔、无孔两幅图同步缩放，三个网页均可单独下载、离线使用。

**[速度阈值与低速区面积对照 · 查看曲线和数据](thresholds/README.md)**　·　[下载阈值交互网页及表格（ZIP）](https://github.com/lukidakahjw/vrfb-pressure-viewer/raw/refs/heads/main/thresholds/vrfb-thresholds.zip)

阈值分析覆盖整片电极的 14,900 个孔外窗口，可调整速度阈值和最小连通面积。下方两个流场网页展示大孔附近的局部逐点数据，图中的死区边界沿用原判据。

**[下载速度场网页（18.9 MB）](https://github.com/lukidakahjw/vrfb-pressure-viewer/raw/refs/heads/main/velocity.html)**　·　[下载压力场网页（19.6 MB）](https://github.com/lukidakahjw/vrfb-pressure-viewer/raw/refs/heads/main/index.html)　·　[下载整个项目（ZIP）](https://github.com/lukidakahjw/vrfb-pressure-viewer/archive/refs/heads/main.zip)

![模型 A 的速率、流向和死区边界](08-A-speed-direction.png)

## 查看压力场与速度场

1. 用新版 Edge 或 Chrome 打开下载好的 HTML。速度场用 `velocity.html`，压力场用 `index.html`。如下载了整个项目，请先解压 ZIP。
2. 选择模型 A 或 B，用滚轮缩放、拖动平移，单击锁定坐标。左边的全高定位图用于选择纵向位置。
3. 在速度场中选择速率、轴向速度 u 或横向速度 v。等长箭头表示流向，颜色表示所选物理量。分量图以零为中心，向右为 u 正方向，向上为 v 正方向。
4. 选择「死区特写」可查看孔边实例。用「死区定位」切换不同位置。灰色表示纤维，死区轮廓在压力图和速率图上为红色，在分量图上为紫色。
5. 两幅图共用色标。比较不同视野时请固定色标，或手动输入上下限。「保存当前对照图」导出 PNG。速度网页的「导出视野 CSV」会保存左右两个工况的坐标、两项速度分量、速率和区域标记。

## 压力场与速度场的数据范围及工况

采样区域为 x = 14.5–15.5 mm，y = 0–5 mm，覆盖宽 200 μm 的中央大孔及其上、下游各 400 μm。每个工况有 501 × 2,501 个采样点，间距为 2 μm，四个工况合计 5,012,004 个点。流向从左至右。

| 导出编号 | 电极排列 | 工况 |
| --- | --- | --- |
| A0 | A | 无大孔 |
| A1 | A | 有大孔 |
| B0 | B | 无大孔 |
| B1 | B | 有大孔 |

四个工况统一至入口速度 0.297 mm/s。B0 由双倍入口条件的压力与速度线性折算，其余三组采用导出工况。压力沿用 COMSOL 表压基准。压力、速率的存储步长分别为 0.0001 Pa 和 0.0001 mm/s，显示位数不代表仿真精度。

死区边界由完整电极速度场确定，随后裁剪至上述范围。低速点速率低于入口速度的 10%，按八邻域连通，保留面积至少 100 μm²、至少含 3 个低速核心点且不接触计算域外边界的区域。核心点的上、下、左、右均为孔隙点。死区列表使用完整连通域的质心和面积，质心落在范围外的区域仍可能有部分边界出现在图中。

速率按原始分量的平方和开方计算。速度分量与速率分别以 0.0001 mm/s 的步长存储，使用舍入后的分量重算速率时，末位可能有一个单位的差异。死区判定沿用舍入前的结果。对比大孔对周围多孔电极死区的影响时，两工况均应排除中央 200 μm 区域。网页保留中央流体区域用于观察流场。

## 用 Python 读取

在解压目录中使用 Python 3.9 或更高版本运行，无须安装第三方库。若需要四个工况的压力和分量速度，请执行下列命令。程序会在写入前逐点核对坐标、速率、材料和死区标记，并在 `velocity_fields` 中输出四份压缩 CSV。

```console
python read_velocity.py --pressure
```

只需速度时，省略 `--pressure`。以下示例将 B1 的速度数据导出为普通 CSV。

```console
python read_velocity.py --case B1 --plain --out example
```

保留原压力读取程序。以下命令将压力、速率和区域标记写入 `fields` 目录。

```console
python read_fields.py
```

已有同名文件时程序会停止，请另选输出目录。每组超过一百万行，建议直接用程序处理。若只需单点或局部数据，可按网格索引读取。

```python
from read_velocity import read_data, decode, point

cases = read_data()
for name in ("A0", "A1"):
    field = decode(cases[name])
    print(name, point(field, ix=250, iy=1250))
```

| 字段 | 含义 |
| --- | --- |
| x_mm, y_mm | 采样坐标，单位 mm，x 方向变化最快 |
| p_Pa | 表压，单位 Pa |
| u_mm_s, v_mm_s | 沿 x 和 y 方向的有符号速度分量，单位 mm/s |
| speed_mm_s | 速率大小，单位 mm/s |
| material | fluid 表示流体，solid 表示纤维，missing 表示场值缺失 |
| deadzone | 1 表示流动死区，0 表示其他流体点。纤维和缺测点的物理量与标记留空 |

## 高清图件

[全域压力](01-overview.png) · [大孔邻域](02-neighborhood.png) · [模型 A 下游](03-A-downstream.png) · [模型 B 上游](04-B-upstream.png) · [截面平均压力](05-profile.png) · [纤维间等压线](06-isobars.png)

[邻域速率](07-speed-neighborhood.png) · [模型 A 速率与流向](08-A-speed-direction.png) · [模型 B 速率与流向](09-B-speed-direction.png) · [横向速度 v](10-transverse-velocity.png) · [轴向速度 u](11-axial-velocity.png)

图 6、8、9 的局部放大图按几何圆心绘制纤维，插值仅用于显示。逐点流场数据限于上述 1 mm × 5 mm 邻域。仓库不含全域原始求解文件。
