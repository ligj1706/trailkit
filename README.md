# trailkit

[English](#english) | [中文](#中文)

---

## English

### About

`trailkit` is a pure Python GPS track format converter supporting **KML**, **GPX**, **FIT**, and **TCX** formats.

### Supported Formats

| Format | Description | Best For |
|--------|-------------|----------|
| **KML** | Keyhole Markup Language | Google Earth, Google Maps visualization |
| **GPX** | GPS Exchange Format | Universal standard, most apps and devices |
| **FIT** | Flexible & Interoperable Data Transfer | Garmin devices, fitness tracking |
| **TCX** | Training Center XML | Garmin Connect, training analysis |

### Installation

```bash
pip install fit-tool
```

### Usage

```bash
# KML conversions
python kml_to_fit.py input.kml    # KML → FIT
python kml_to_gpx.py input.kml     # KML → GPX
python kml_to_tcx.py input.kml     # KML → TCX

# GPX conversions
python gpx_to_kml.py input.gpx     # GPX → KML
python gpx_to_fit.py input.gpx     # GPX → FIT
```

Output file is created with the new extension in the same directory.

### License

MIT License - see [LICENSE](LICENSE) file.

---

## 中文

### 简介

`trailkit` 是一个纯 Python 编写的 GPS 轨迹格式转换器，支持 **KML**、**GPX**、**FIT** 和 **TCX** 格式之间的相互转换。

### 支持的格式

| 格式 | 说明 | 适用场景 |
|------|------|----------|
| **KML** | Google Earth 标记语言 | Google Earth、Google Maps 可视化 |
| **GPX** | GPS 交换格式 | 通用标准，大多数 App 和设备 |
| **FIT** | Garmin 灵活数据传输格式 | Garmin 设备、运动健身记录 |
| **TCX** | Training Center XML | Garmin Connect、训练分析 |

### 安装

```bash
pip install fit-tool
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
