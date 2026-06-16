#!/usr/bin/env python3
"""KML to GPX converter - Convert KML files to GPX format."""

import sys
import os
import datetime
from xml.etree import ElementTree as ET

GPX_NS = "http://www.topografix.com/GPX/1/1"


def parse_kml(kml_path):
    """Parse KML file and return points list."""
    tree = ET.parse(kml_path)
    root = tree.getroot()
    points = []
    
    for track in root.iter():
        if not (track.tag.endswith('}Track') or track.tag == 'Track'):
            continue
        
        when_elements = list(track.findall('when'))
        if not when_elements:
            when_elements = list(track.findall('{http://www.opengis.net/kml/2.2}when'))
        if not when_elements:
            when_elements = list(track.findall('{http://www.google.com/kml/ext/2.2}when'))
        
        coord_elements = list(track.findall('coord'))
        if not coord_elements:
            coord_elements = list(track.findall('{http://www.opengis.net/kml/2.2}coord'))
        if not coord_elements:
            coord_elements = list(track.findall('{http://www.google.com/kml/ext/2.2}coord'))
        
        for i, coord in enumerate(coord_elements):
            if coord.text:
                parts = coord.text.strip().split()
                if len(parts) >= 3:
                    lon, lat, alt = float(parts[0]), float(parts[1]), float(parts[2])
                    timestamp = None
                    if when_elements and i < len(when_elements) and when_elements[i].text:
                        try:
                            ts = when_elements[i].text.replace('Z', '+00:00')
                            timestamp = datetime.datetime.fromisoformat(ts)
                        except:
                            pass
                    points.append((lat, lon, alt, timestamp))
    
    return points


def write_gpx(points, output_path):
    """Write points to GPX file."""
    root = ET.Element(f"{{{GPX_NS}}}gpx")
    root.set("version", "1.1")
    root.set("creator", "trailkit")
    root.set("xmlns", GPX_NS)
    
    trk = ET.SubElement(root, f"{{{GPX_NS}}}trk")
    trkseg = ET.SubElement(trk, f"{{{GPX_NS}}}trkseg")
    
    for lat, lon, alt, timestamp in points:
        trkpt = ET.SubElement(trkseg, f"{{{GPX_NS}}}trkpt")
        trkpt.set("lat", str(lat))
        trkpt.set("lon", str(lon))
        
        if alt is not None:
            ele = ET.SubElement(trkpt, f"{{{GPX_NS}}}ele")
            ele.text = str(alt)
        
        if timestamp:
            time_elem = ET.SubElement(trkpt, f"{{{GPX_NS}}}time")
            time_elem.text = timestamp.isoformat()
    
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(output_path, encoding="UTF-8", xml_declaration=True)


def main():
    if len(sys.argv) < 2:
        print("Usage: python kml_to_gpx.py <kml_file>")
        print("Output: <kml_file>.gpx")
        sys.exit(1)
    
    input_path = sys.argv[1]
    if not os.path.exists(input_path):
        print(f"Error: File not found: {input_path}")
        sys.exit(1)
    
    output_path = input_path.replace('.kml', '.gpx')
    
    print(f"KML to GPX")
    print(f"Input:  {input_path}")
    
    points = parse_kml(input_path)
    print(f"Points: {len(points)}")
    
    write_gpx(points, output_path)
    print(f"Output: {output_path}")
    print(f"Done! ({os.path.getsize(output_path)} bytes)")


if __name__ == '__main__':
    main()
