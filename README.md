# trailkit

GPS track format converter - Convert between KML, GPX, FIT, and TCX formats.

## Installation

```bash
pip install fit-tool
```

## Usage

```bash
# KML conversions
python kml_to_fit.py input.kml    # KML → FIT
python kml_to_gpx.py input.kml   # KML → GPX
python kml_to_tcx.py input.kml   # KML → TCX

# GPX conversions
python gpx_to_kml.py input.gpx   # GPX → KML
python gpx_to_fit.py input.gpx   # GPX → FIT
```

Output file is created with the new extension.

## License

MIT
