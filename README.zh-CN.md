# trailkit

[English](README.md) | [中文](README.zh-CN.md)

---

## 简介

`trailkit` 是一个纯 Python 编写的 GPS 轨迹格式转换器，支持 **KML**、**GPX**、**FIT** 和 **TCX** 格式之间的相互转换。

### 支持的格式

| 格式 | 说明 | 适用场景 |
|------|------|----------|
| **KML** | Google Earth 标记语言 - 用于在 Google Earth/Maps 中可视化轨迹 | 地图可视化、地理叠加显示 |
| **GPX** | GPS 交换格式 - 开放的 XML 标准，包含轨迹点（经纬度、海拔、时间戳） | 通用标准，跨应用和设备分享 |
| **FIT** | Garmin 二进制格式 - 文件最小，包含完整传感器数据（GPS、心率、踏频、功率） | Garmin 设备、健身平台（Strava 等） |
| **TCX** | Training Center XML - 扩展版 GPX，额外支持圈数数据、心率、踏频、速度 | Garmin Connect、多运动项目、训练分析 |

### 安装

```bash
git clone https://github.com/ligj1706/trailkit.git
cd trailkit
```

### 使用方法

```bash
# KML 转换
python kml_to_fit.py input.kml    # KML → FIT
python kml_to_gpx.py input.kml    # KML → GPX
python kml_to_tcx.py input.kml    # KML → TCX

# GPX 转换
python gpx_to_kml.py input.gpx    # GPX → KML
python gpx_to_fit.py input.gpx    # GPX → FIT
```

输出文件将在同一目录下创建，自动使用新格式的扩展名。

### 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件。
