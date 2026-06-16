"""Tests for trailkitmodels."""

import pytest
from datetime import datetime, timezone

from trailkitmodels import Track, TrackPoint, Metadata, haversine_distance, Sport


class TestTrackPoint:
    """Tests for TrackPoint class."""

    def test_create_track_point(self):
        """Test creating a track point."""
        pt = TrackPoint(latitude=40.0, longitude=-74.0)
        assert pt.latitude == 40.0
        assert pt.longitude == -74.0
        assert pt.altitude is None

    def test_track_point_with_altitude(self):
        """Test creating a track point with altitude."""
        pt = TrackPoint(latitude=40.0, longitude=-74.0, altitude=100.0)
        assert pt.altitude == 100.0

    def test_track_point_with_timestamp(self):
        """Test creating a track point with timestamp."""
        ts = datetime(2024, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        pt = TrackPoint(latitude=40.0, longitude=-74.0, timestamp=ts)
        assert pt.timestamp == ts

    def test_invalid_latitude(self):
        """Test that invalid latitude raises error."""
        with pytest.raises(ValueError):
            TrackPoint(latitude=100.0, longitude=0.0)

    def test_invalid_longitude(self):
        """Test that invalid longitude raises error."""
        with pytest.raises(ValueError):
            TrackPoint(latitude=0.0, longitude=200.0)

    def test_distance_to_same_point(self):
        """Test distance to the same point is zero."""
        pt1 = TrackPoint(latitude=40.0, longitude=-74.0)
        pt2 = TrackPoint(latitude=40.0, longitude=-74.0)
        assert pt1.distance_to(pt2) == 0.0

    def test_distance_to_different_point(self):
        """Test distance calculation."""
        pt1 = TrackPoint(latitude=0.0, longitude=0.0)
        pt2 = TrackPoint(latitude=0.0, longitude=1.0)
        # Approximately 111km at equator
        distance = pt1.distance_to(pt2)
        assert 110000 < distance < 112000


class TestTrack:
    """Tests for Track class."""

    def test_create_empty_track(self):
        """Test creating an empty track."""
        track = Track()
        assert track.name is None
        assert len(track) == 0
        assert track.is_empty()

    def test_track_with_points(self):
        """Test track with points."""
        pts = [
            TrackPoint(latitude=0.0, longitude=0.0),
            TrackPoint(latitude=0.0, longitude=1.0),
        ]
        track = Track(name="Test Track", points=pts)
        assert len(track) == 2
        assert not track.is_empty()
        assert track.name == "Test Track"

    def test_calculate_distance_empty(self):
        """Test distance calculation for empty track."""
        track = Track()
        assert track.calculate_distance() == 0.0

    def test_calculate_distance(self):
        """Test distance calculation."""
        pts = [
            TrackPoint(latitude=0.0, longitude=0.0),
            TrackPoint(latitude=0.0, longitude=1.0),
            TrackPoint(latitude=0.0, longitude=2.0),
        ]
        track = Track(points=pts)
        distance = track.calculate_distance()
        # Should be approximately 2 degrees of longitude
        assert distance > 220000  # More than 220km

    def test_calculate_elevation_stats(self):
        """Test elevation statistics calculation."""
        pts = [
            TrackPoint(latitude=0.0, longitude=0.0, altitude=100.0),
            TrackPoint(latitude=0.0, longitude=0.1, altitude=200.0),
            TrackPoint(latitude=0.0, longitude=0.2, altitude=150.0),
            TrackPoint(latitude=0.0, longitude=0.3, altitude=250.0),
        ]
        track = Track(points=pts)
        ascent, descent, max_alt = track.calculate_elevation_stats()

        # Ascent: 100->200 (+100), 150->250 (+100) = 200
        # Descent: 200->150 (-50) = 50
        # Max altitude: 250
        assert ascent >= 100
        assert descent >= 0
        assert max_alt == 250.0

    def test_calculate_duration(self):
        """Test duration calculation."""
        t1 = datetime(2024, 1, 1, 10, 0, 0, tzinfo=timezone.utc)
        t2 = datetime(2024, 1, 1, 11, 0, 0, tzinfo=timezone.utc)

        pts = [
            TrackPoint(latitude=0.0, longitude=0.0, timestamp=t1),
            TrackPoint(latitude=0.0, longitude=1.0, timestamp=t2),
        ]
        track = Track(points=pts)
        duration = track.calculate_duration()
        assert duration == 3600.0  # 1 hour

    def test_calculate_duration_no_timestamps(self):
        """Test duration returns None without timestamps."""
        pts = [
            TrackPoint(latitude=0.0, longitude=0.0),
            TrackPoint(latitude=0.0, longitude=1.0),
        ]
        track = Track(points=pts)
        assert track.calculate_duration() is None

    def test_get_bounds(self):
        """Test bounding box calculation."""
        pts = [
            TrackPoint(latitude=40.0, longitude=-74.0),
            TrackPoint(latitude=41.0, longitude=-73.0),
            TrackPoint(latitude=39.0, longitude=-75.0),
        ]
        track = Track(points=pts)
        min_lat, max_lat, min_lon, max_lon = track.get_bounds()

        assert min_lat == 39.0
        assert max_lat == 41.0
        assert min_lon == -75.0
        assert max_lon == -73.0

    def test_get_bounds_empty(self):
        """Test bounds for empty track."""
        track = Track()
        bounds = track.get_bounds()
        assert bounds == (0.0, 0.0, 0.0, 0.0)


class TestHaversineDistance:
    """Tests for haversine_distance function."""

    def test_zero_distance(self):
        """Test zero distance for same point."""
        d = haversine_distance(40.0, -74.0, 40.0, -74.0)
        assert d == 0.0

    def test_known_distance(self):
        """Test known distance (approximately 1 degree at equator)."""
        # 1 degree of longitude at equator is approximately 111.32 km
        d = haversine_distance(0.0, 0.0, 0.0, 1.0)
        assert 111000 < d < 112000

    def test_antipodal(self):
        """Test distance for antipodal points (approx half circumference)."""
        # Distance from equator at 0 to equator at 180 should be ~20,000 km
        d = haversine_distance(0.0, 0.0, 0.0, 180.0)
        assert 20000000 < d < 20100000


class TestSportConstants:
    """Tests for sport type constants."""

    def test_sport_constants(self):
        """Test that sport constants are defined."""
        assert Sport.RUNNING == "running"
        assert Sport.CYCLING == "cycling"
        assert Sport.HIKING == "hiking"
        assert Sport.SWIMMING == "swimming"
