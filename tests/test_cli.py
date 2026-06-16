"""Tests for trailkitCLI."""

import pytest
from unittest.mock import patch
import sys

from trailkitcli import (
    detect_format,
    format_distance,
    format_duration,
    main,
)


class TestDetectFormat:
    """Tests for format detection."""

    def test_detect_kml(self):
        """Test KML detection."""
        assert detect_format("test.kml") == "kml"
        assert detect_format("test.KML") == "kml"

    def test_detect_gpx(self):
        """Test GPX detection."""
        assert detect_format("test.gpx") == "gpx"
        assert detect_format("route.GPX") == "gpx"

    def test_detect_fit(self):
        """Test FIT detection."""
        assert detect_format("activity.fit") == "fit"
        assert detect_format("record.FIT") == "fit"

    def test_detect_tcx(self):
        """Test TCX detection."""
        assert detect_format("training.tcx") == "tcx"
        assert detect_format("workout.TCX") == "tcx"

    def test_detect_unknown(self):
        """Test unknown format returns None."""
        assert detect_format("test.txt") is None
        assert detect_format("test.json") is None
        assert detect_format("test.csv") is None


class TestFormatHelpers:
    """Tests for formatting helper functions."""

    def test_format_distance_kilometers(self):
        """Test distance formatting in kilometers."""
        assert "km" in format_distance(1000)
        assert "1.00 km" in format_distance(1000)

    def test_format_distance_meters(self):
        """Test distance formatting in meters."""
        assert "500 m" in format_distance(500)
        assert "m" in format_distance(500) and "km" not in format_distance(500)

    def test_format_duration_hours(self):
        """Test duration formatting with hours."""
        result = format_duration(3661)  # 1 hour, 1 minute, 1 second
        assert "h" in result

    def test_format_duration_minutes(self):
        """Test duration formatting with minutes."""
        result = format_duration(120)  # 2 minutes
        assert "m" in result

    def test_format_duration_seconds(self):
        """Test duration formatting in seconds only."""
        result = format_duration(45)
        assert "s" in result


class TestMain:
    """Tests for main CLI entry point."""

    def test_main_no_args(self):
        """Test main with no arguments shows help."""
        with patch.object(sys, "argv", ["trailkit]):
            with pytest.raises(SystemExit) as exc_info:
                main()
            # argparse exits with 0 when showing help
            assert exc_info.value.code == 0

    def test_main_version(self):
        """Test main --version."""
        with patch.object(sys, "argv", ["trailkit, "--version"]):
            with pytest.raises(SystemExit) as exc_info:
                main()
            # Version should exit with 0
            assert exc_info.value.code == 0

    def test_main_convert_missing_args(self):
        """Test convert command with missing arguments."""
        with patch.object(sys, "argv", ["trailkit, "convert"]):
            with pytest.raises(SystemExit) as exc_info:
                main()
            # argparse exits with 2 for missing required args
            assert exc_info.value.code == 2
