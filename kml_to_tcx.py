#!/usr/bin/env python3
"""KML to TCX converter - Convert KML files to Garmin TCX format."""

import sys
import os
import datetime
from xml.etree import ElementTree as ET

TCX_NS = "http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"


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


def write_tcx(points, output_path):
    """Write points to TCX file."""
    root = ET.Element(f"{{{TCX_NS}}}TrainingCenterDatabase")
    root.set("xmlns", TCX_NS)
    
    activities = ET.SubElement(root, f"{{{TCX_NS}}}Activities")
    activity = ET.SubElement(activities, f"{{{TCX_NS}}}Activity")
    activity.set("Sport", "Hiking")
    
    author = ET.SubElement(activity, f"{{{TCX_NS}}}Creator")
    author.set("xsi:type", "Device_t")
    author_name = ET.SubElement(author, f"{{{TCX_NS}}}Name")
    author_name.text = "trailkit"
    
    lap = ET.SubElement(activity, f"{{{TCX_NS}}}Lap")
    lap.set("StartTime", datetime.datetime.now(datetime.timezone.utc).isoformat())
    
    trackpoints = ET.SubElement(lap, f"{{{TCX_NS}}}Track")
    
    for lat, lon, alt, timestamp in points:
        trkpt = ET.SubElement(trackpoints, f"{{{TCX_NS}}}Trackpoint")
        
        time_elem = ET.SubElement(trkpt, f"{{{TCX_NS}}}Time")
        time_elem.text = (timestamp or datetime.datetime.now(datetime.timezone.utc)).isoformat()
        
        pos = ET.SubElement(trkpt, f"{{{TCX_NS}}}Position")
        lat_elem = ET.SubElement(pos, f"{{{TCX_NS}}}LatitudeDegrees")
        lat_elem.text = str(lat)
        lon_elem = ET.SubElement(pos, f"{{{TCX_NS}}}LongitudeDegrees")
        lon_elem.text = str(lon)
        
        if alt is not None:
            alt_elem = ET.SubElement(trkpt, f"{{{TCX_NS}}}AltitudeMeters")
            alt_elem.text = str(alt)
    
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(output_path, encoding="UTF-8", xml_declaration=True)


def main():
    if len(sys.argv) < 2:
        print("Usage: python kml_to_tcx.py <kml_file>")
        print("Output: <kml_file>.tcx")
        sys.exit(1)
    
    input_path = sys.argv[1]
    if not os.path.exists(input_path):
        print(f"Error: File not found: {input_path}")
        sys.exit(1)
    
    output_path = input_path.replace('.kml', '.tcx')
    
    print(f"KML to TCX")
    print(f"Input:  {input_path}")
    
    points = parse_kml(input_path)
    print(f"Points: {len(points)}")
    
    write_tcx(points, output_path)
    print(f"Output: {output_path}")
    print(f"Done! ({os.path.getsize(output_path)} bytes)")


if __name__ == '__main__':
    main()
