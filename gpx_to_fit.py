#!/usr/bin/env python3
"""GPX to FIT converter - Convert GPX files to Garmin FIT format."""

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

GPX_NS = "http://www.topografix.com/GPX/1/1"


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


def write_fit(points, output_path):
    """Write points to FIT file."""
    if not points:
        raise ValueError("No points to write")
    
    if points[0][3]:
        start_time = points[0][3]
        if start_time.tzinfo is None:
            start_time = start_time.replace(tzinfo=datetime.timezone.utc)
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
    
    time_increment_ms = 6000
    current_timestamp_ms = start_timestamp
    
    for lon, lat, alt, _ in points:
        record = RecordMessage()
        record.position_lat = lat
        record.position_long = lon
        record.altitude = alt if alt else 0
        record.distance = 0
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
    lap.total_elapsed_time = 0
    lap.total_timer_time = 0
    lap.total_distance = 0
    lap.sport = Sport.HIKING
    lap.sub_sport = SubSport.TRAIL
    builder.add(lap)
    
    session = SessionMessage()
    session.start_time = start_timestamp
    session.sport = Sport.HIKING
    session.sub_sport = SubSport.TRAIL
    session.num_laps = 1
    builder.add(session)
    
    activity = ActivityMessage()
    activity.timestamp = current_timestamp_ms
    activity.num_sessions = 1
    builder.add(activity)
    
    fit_file = builder.build()
    fit_file.to_file(output_path)


def main():
    if len(sys.argv) < 2:
        print("Usage: python gpx_to_fit.py <gpx_file>")
        print("Output: <gpx_file>.fit")
        sys.exit(1)
    
    input_path = sys.argv[1]
    if not os.path.exists(input_path):
        print(f"Error: File not found: {input_path}")
        sys.exit(1)
    
    output_path = input_path.replace('.gpx', '.fit')
    
    print(f"GPX to FIT")
    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    
    points = read_gpx(input_path)
    print(f"Points: {len(points)}")
    
    write_fit(points, output_path)
    print(f"Done! ({os.path.getsize(output_path)} bytes)")


if __name__ == '__main__':
    main()
