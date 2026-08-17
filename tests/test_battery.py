"""Tests for battery bank sizing."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from calculations.battery import calculate_battery


class TestBattery:
    def test_known_value(self):
        # 600 kWh/month -> 20 kWh/day; 4 h backup -> 3.33 kWh
        # C = 3333 Wh / (0.8 * 0.95) = 4386 Wh -> 91.4 Ah @ 48V
        r = calculate_battery(600, backup_hours=4, voltage=48, dod=0.8, efficiency=0.95)
        assert r["required_capacity_wh"] == pytest.approx(4386, rel=0.01)
        assert r["required_capacity_ah"] == pytest.approx(91.4, rel=0.02)
        assert r["recommended_bank"] == "1 x 48V 100Ah"

    def test_zero_consumption(self):
        assert calculate_battery(0) is None

    def test_invalid_dod(self):
        with pytest.raises(ValueError):
            calculate_battery(600, dod=1.5)

    def test_longer_backup_needs_more_capacity(self):
        short = calculate_battery(600, backup_hours=2)
        long = calculate_battery(600, backup_hours=8)
        assert long["required_capacity_wh"] > short["required_capacity_wh"]
