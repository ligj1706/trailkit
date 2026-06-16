# trailkit

[English](README.md) | [中文](README.zh-CN.md)

---

## About

`trailkit` is a pure Python GPS track format converter supporting **KML**, **GPX**, **FIT**, and **TCX** formats.

### Supported Formats

| Format | Description | Best For |
|--------|-------------|----------|
| **KML** | Keyhole Markup Language - for map visualization in Google Earth/Maps | Visualizing tracks on maps, geographic overlays |
| **GPX** | GPS Exchange Format - open XML standard with track points (lat, lon, elevation, timestamp) | Universal standard, sharing across apps and devices |
| **FIT** | Garmin's binary format - most compact with full sensor data (GPS, HR, cadence, power) | Garmin devices, fitness platforms (Strava, etc.) |
| **TCX** | Training Center XML - extended GPX with lap data, cadence, heart rate, speed | Garmin Connect, multi-sport activities, training analysis |

### Installation

```bash
git clone https://github.com/ligj1706/trailkit.git
cd trailkit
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
