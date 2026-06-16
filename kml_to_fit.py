#!/usr/bin/env python3
"""KML to FIT converter - Convert KML files to Garmin FIT format."""

import sys
import os
import datetime
from xml.etree import ElementTree as ET

try:
    from fit_tool.fit_file_builder import FitFileBuilder
    from fit_tool.profile.messages.file_id_message import FileIdMessage
    from fit_tool.profile.messages.file_creator_message import FileCreatorMessage
    from fit_tool.profile.messages.event_message import EventMessage
    from fit_tool.profile.messages.record_message import RecordMessage
    from fit_tool.profile.messages.session_message import SessionMessage
    from fit_tool.profile.messages.lap_message import LapMessage
    from fit_tool.profile.messages.activity_message import ActivityMessage
    from fit_tool.profile.profile_type import (
        FileType, Manufacturer, Sport, SubSport, Event, EventType
    )
except ImportError:
    print("Error: fit-tool not installed. Run: pip install fit-tool")
    sys.exit(1)


def parse_kml(kml_path):
    """Parse KML file and return points and metadata."""
    tree = ET.parse(kml_path)
    root = tree.getroot()
    
    points = []
    metadata = {
        'distance': 0,
        'duration': 0,
        'accum_uphill': 0,
        'accum_downhill': 0,
    }
    
    # Get all namespaces from root
    namespaces = {'kml': 'http://www.opengis.net/kml/2.2', 'ext': 'http://www.google.com/kml/ext/2.2'}
    
    # Try to find Data elements with any namespace
    for elem in root.iter():
        if elem.tag.endswith('}Data') or elem.tag == 'Data':
            name = elem.get('name')
            value_elem = elem.find('value') or elem.find('{}value') or elem.find('{http://www.opengis.net/kml/2.2}value')
            if value_elem is not None and value_elem.text:
                try:
                    metadata[name] = float(value_elem.text)
                except:
                    pass
    
    # Find Track elements - try all namespace combinations
    for track in root.iter():
        if not (track.tag.endswith('}Track') or track.tag == 'Track'):
            continue
        
        # Get when and coord elements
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
            coord_text = coord.text.strip() if coord.text else None
            when_text = None
            if when_elements and i < len(when_elements) and when_elements[i].text:
                when_text = when_elements[i].text.strip()
            
            if coord_text:
                parts = coord_text.split()
                if len(parts) >= 3:
                    lon, lat, alt = float(parts[0]), float(parts[1]), float(parts[2])
                    points.append((lon, lat, alt, when_text))
    
    return points, metadata


def create_fit(points, metadata, output_path):
    """Create FIT file with proper metadata."""
    if not points:
        raise ValueError("No track points")
    
    if points[0][3]:
        try:
            time_str = points[0][3].replace('Z', '+00:00')
            start_time = datetime.datetime.fromisoformat(time_str)
            if start_time.tzinfo is None:
                start_time = start_time.replace(tzinfo=datetime.timezone.utc)
        except:
            start_time = datetime.datetime.now(datetime.timezone.utc)
    else:
        start_time = datetime.datetime.now(datetime.timezone.utc)
    
    start_timestamp = round(start_time.timestamp() * 1000)
    
    builder = FitFileBuilder(auto_define=True, min_string_size=50)
    
    file_id = FileIdMessage()
    file_id.type = FileType.ACTIVITY
    file_id.manufacturer = Manufacturer.GARMIN
    file_id.product = 3571
    file_id.serial_number = 0x12345678
    file_id.time_created = start_timestamp
    builder.add(file_id)
    
    file_creator = FileCreatorMessage()
    file_creator.software_version = 350
    file_creator.hardware_version = 1
    builder.add(file_creator)
    
    start_event = EventMessage()
    start_event.event = Event.TIMER
    start_event.event_type = EventType.START
    start_event.timestamp = start_timestamp
    start_event.event_group = 0
    builder.add(start_event)
    
    total_distance = metadata.get('distance', 0)
    num_points = len(points)
    
    duration_sec = metadata.get('duration', 0)
    if duration_sec > 0 and num_points > 1:
        time_increment_ms = int((duration_sec * 1000) / num_points)
    else:
        time_increment_ms = 6000
    
    current_timestamp_ms = start_timestamp
    
    for i, (lon, lat, alt, _) in enumerate(points):
        if i > 0:
            current_distance = (total_distance / num_points) * i
        else:
            current_distance = 0.0
        
        record = RecordMessage()
        record.position_lat = lat
        record.position_long = lon
        record.altitude = alt if alt else 0
        record.distance = current_distance
        record.timestamp = current_timestamp_ms
        
        builder.add(record)
        current_timestamp_ms += time_increment_ms
    
    stop_event = EventMessage()
    stop_event.event = Event.TIMER
    stop_event.event_type = EventType.STOP
    stop_event.timestamp = current_timestamp_ms
    stop_event.event_group = 0
    builder.add(stop_event)
    
    lap = LapMessage()
    lap.start_time = start_timestamp
    lap.total_elapsed_time = duration_sec
    lap.total_timer_time = duration_sec
    lap.total_distance = total_distance
    lap.total_ascent = metadata.get('accum_uphill', 0)
    lap.total_descent = metadata.get('accum_downhill', 0)
    lap.lap_trigger = 1
    lap.sport = Sport.HIKING
    lap.sub_sport = SubSport.TRAIL
    builder.add(lap)
    
    session = SessionMessage()
    session.start_time = start_timestamp
    session.sport = Sport.HIKING
    session.sub_sport = SubSport.TRAIL
    session.total_elapsed_time = duration_sec
    session.total_timer_time = duration_sec
    session.total_distance = total_distance
    session.total_ascent = metadata.get('accum_uphill', 0)
    session.total_descent = metadata.get('accum_downhill', 0)
    session.num_laps = 1
    session.first_lap_index = 0
    session.last_lap_index = 0
    builder.add(session)
    
    activity = ActivityMessage()
    activity.timestamp = current_timestamp_ms
    activity.total_timer_time = duration_sec
    activity.num_sessions = 1
    builder.add(activity)
    
    fit_file = builder.build()
    fit_file.to_file(output_path)
    
    return num_points, total_distance


def main():
    if len(sys.argv) < 2:
        print("Usage: python kml_to_fit.py <kml_file>")
        print("Output: <kml_file>.fit")
        sys.exit(1)
    
    kml_path = sys.argv[1]
    if not os.path.exists(kml_path):
        print(f"Error: File not found: {kml_path}")
        sys.exit(1)
    
    fit_path = kml_path.replace('.kml', '.fit')
    
    print(f"KML to FIT")
    print(f"Input:  {kml_path}")
    
    points, metadata = parse_kml(kml_path)
    print(f"Points: {len(points)}")
    print(f"Distance: {metadata.get('distance', 0)/1000:.2f} km")
    print(f"Duration: {metadata.get('duration', 0)/3600:.2f} hours")
    print(f"Ascent: {metadata.get('accum_uphill', 0)} m")
    
    create_fit(points, metadata, fit_path)
    print(f"Output: {fit_path}")
    print(f"Done! ({os.path.getsize(fit_path)} bytes)")


if __name__ == '__main__':
    main()
