# 液流电池电极孔隙压力场

在同一坐标比较模型 A、B 各自开孔前后的压力、速率和流动死区。两幅图同步缩放，光标读数来自同一采样点。网页内置数据，可离线打开。

**[下载整个项目（ZIP）](https://github.com/lukidakahjw/vrfb-pressure-viewer/archive/refs/heads/main.zip)**　·　[单独下载离线网页](https://github.com/lukidakahjw/vrfb-pressure-viewer/raw/refs/heads/main/index.html)　·　[查看局部等压线](06-isobars.png)

## 查看数据

1. 下载并解压 ZIP，用新版 Edge 或 Chrome 打开 `index.html`。也可只下载此 HTML 文件。若浏览器显示源码，请先将文件保存为 HTML 再打开。
2. 选择模型 A 或 B，用滚轮缩放、拖动平移，单击锁定坐标。左边的全高定位图用于选择纵向位置。
3. 选择「死区特写」可查看孔边实例。用「死区定位」切换不同位置。红线来自原速度场判定，灰白色表示纤维。
4. 两幅图共用色标。比较不同视野时请固定色标，或手动输入上下限。可用「保存当前对照图」导出 PNG。

## 数据范围与工况

采样区域为 x = 14.5–15.5 mm，y = 0–5 mm，覆盖宽 200 μm 的中央大孔及其上、下游各 400 μm。每个工况有 501 × 2,501 个采样点，间距为 2 μm，四个工况合计 5,012,004 个点。流向从左至右。

| 导出编号 | 电极排列 | 工况 |
| --- | --- | --- |
| A0 | A | 无大孔 |
| A1 | A | 有大孔 |
| B0 | B | 无大孔 |
| B1 | B | 有大孔 |

四个工况统一至入口速度 0.297 mm/s。B0 由双倍入口条件的压力与速度线性折算，其余三组采用导出工况。压力沿用 COMSOL 表压基准。压力、速率的存储步长分别为 0.0001 Pa 和 0.0001 mm/s，显示位数不代表仿真精度。

死区边界由完整电极速度场确定，随后裁剪至上述范围。低速点速率低于入口速度的 10%，按八邻域连通，保留面积至少 100 μm²、至少含 3 个低速核心点且不接触计算域外边界的区域。核心点的上、下、左、右均为孔隙点。死区列表使用完整连通域的质心和面积，质心落在范围外的区域仍可能有部分边界出现在图中。

## 用 Python 读取

使用 Python 3.9 或更高版本，无须安装第三方库。在解压目录中运行以下命令，可将全部四组数据导出到 `fields` 目录，每组对应一个压缩 CSV。

```console
python read_fields.py
```

只需一组时，可以指定编号并导出未压缩的 CSV。

```console
python read_fields.py --case A0 --plain --out example
```

已有同名文件时程序会停止，请另选输出目录。每组超过一百万行，建议直接用程序处理。若只需单点或局部数据，可按网格索引读取。

```python
from read_fields import read_data, decode, point

cases = read_data()
for name in ("A0", "A1"):
    field = decode(cases[name])
    print(name, point(field, ix=250, iy=1250))
```

| 字段 | 含义 |
| --- | --- |
| x_mm, y_mm | 采样坐标，单位 mm，x 方向变化最快 |
| p_Pa | 表压，单位 Pa |
| speed_mm_s | 速率大小，单位 mm/s |
| material | fluid 表示流体，solid 表示纤维，missing 表示场值缺失 |
| deadzone | 1 表示流动死区，0 表示其他流体点。纤维和缺测点的物理量与标记留空 |

## 高清图件

[全域压力](01-overview.png) · [大孔邻域](02-neighborhood.png) · [模型 A 下游](03-A-downstream.png) · [模型 B 上游](04-B-upstream.png) · [截面平均压力](05-profile.png) · [纤维间等压线](06-isobars.png)

图件包括全域概览和局部视野。图 6 根据圆心绘制纤维，压力插值仅供显示。可导出的逐点数据限于上述 1 mm × 5 mm 邻域。网页中保存压力、速率大小与掩膜，不含全域原始求解文件或分量速度。
