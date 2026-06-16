#!/usr/bin/env python3
"""GPX to KML converter - Convert GPX files to KML format."""

import sys
import os
import datetime
from xml.etree import ElementTree as ET

GPX_NS = "http://www.topografix.com/GPX/1/1"
KML_NS = "{http://www.opengis.net/kml/2.2}"
EXT_NS = "{http://www.google.com/kml/ext/2.2}"


def read_gpx(file_path):
    """Read GPX file and return points list."""
    tree = ET.parse(file_path)
    root = tree.getroot()
    points = []
    
    for trk in root.findall(f".//{{{GPX_NS}}}trk"):
        for trkseg in trk.findall(f"{{{GPX_NS}}}trkseg"):
            for trkpt in trkseg.findall(f"{{{GPX_NS}}}trkpt"):
                lat = float(trkpt.get('lat'))
                lon = float(trkpt.get('lon'))
                
                alt = None
                alt_elem = trkpt.find(f"{{{GPX_NS}}}ele")
                if alt_elem is not None and alt_elem.text:
                    alt = float(alt_elem.text)
                
                timestamp = None
                time_elem = trkpt.find(f"{{{GPX_NS}}}time")
                if time_elem is not None and time_elem.text:
                    try:
                        ts = time_elem.text.replace('Z', '+00:00')
                        timestamp = datetime.datetime.fromisoformat(ts)
                    except:
                        pass
                
                points.append((lon, lat, alt, timestamp))
    
    return points


def write_kml(points, output_path):
    """Write points to KML file."""
    kml = ET.Element(f"{KML_NS}kml")
    document = ET.SubElement(kml, f"{KML_NS}Document")
    
    name_elem = ET.SubElement(document, f"{KML_NS}name")
    name_elem.text = "GPS Track"
    
    style = ET.SubElement(document, f"{KML_NS}Style")
    style.set("id", "track")
    linestyle = ET.SubElement(style, f"{KML_NS}LineStyle")
    color = ET.SubElement(linestyle, f"{KML_NS}color")
    color.text = "ff0000ff"
    width = ET.SubElement(linestyle, f"{KML_NS}width")
    width.text = "4"
    
    placemark = ET.SubElement(document, f"{KML_NS}Placemark")
    pm_name = ET.SubElement(placemark, f"{KML_NS}name")
    pm_name.text = "Track"
    style_url = ET.SubElement(placemark, f"{KML_NS}styleUrl")
    style_url.text = "#track"
    
    track = ET.SubElement(placemark, f"{EXT_NS}Track")
    
    for lon, lat, alt, timestamp in points:
        coord = ET.SubElement(track, f"{EXT_NS}coord")
        coord.text = f"{lon} {lat} {alt or 0}"
        
        if timestamp:
            when = ET.SubElement(track, f"{EXT_NS}when")
            when.text = timestamp.isoformat()
    
    tree = ET.ElementTree(kml)
    tree.write(output_path, encoding="UTF-8", xml_declaration=True)


def main():
    if len(sys.argv) < 2:
        print("Usage: python gpx_to_kml.py <gpx_file>")
        print("Output: <gpx_file>.kml")
        sys.exit(1)
    
    input_path = sys.argv[1]
    if not os.path.exists(input_path):
        print(f"Error: File not found: {input_path}")
        sys.exit(1)
    
    output_path = input_path.replace('.gpx', '.kml')
    
    print(f"GPX to KML")
    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    
    points = read_gpx(input_path)
    print(f"Points: {len(points)}")
    
    write_kml(points, output_path)
    print(f"Done! ({os.path.getsize(output_path)} bytes)")


if __name__ == '__main__':
    main()
