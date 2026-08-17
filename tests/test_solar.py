"""Tests for the core solar sizing and panel calculations."""

import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from calculations.solar import (calculate_required_pv, calculate_annual_generation,
                                calculate_co2_reduction)
from calculations.panels import calculate_panels, max_capacity_for_roof
from calculations.losses import calculate_performance_ratio
from calculations.inverter import calculate_inverter


class TestRequiredPV:
    def test_known_value(self):
        # 600 kWh/month, PSH 4.8, PR 0.8 -> 600 / (30*4.8*0.8) = 5.208 kW
        pv = calculate_required_pv(600, 4.8, 0.8)
        assert pv == pytest.approx(5.208, abs=0.01)

    def test_zero_consumption(self):
        assert calculate_required_pv(0, 4.8, 0.8) == 0.0

    def test_invalid_psh_raises(self):
        with pytest.raises(ValueError):
            calculate_required_pv(600, 0, 0.8)

    def test_higher_losses_mean_bigger_system(self):
        small_loss = calculate_required_pv(600, 4.8, 0.85)
        big_loss = calculate_required_pv(600, 4.8, 0.70)
        assert big_loss > small_loss


class TestPanels:
    def test_rounding_up(self):
        # 5.23 kW required with 550 W panels -> ceil(5230/550) = 10 panels -> 5.5 kW
        r = calculate_panels(5.23, 550, 2.6, 80)
        assert r["panel_count"] == 10
        assert r["actual_capacity_kw"] == 5.5
        assert r["required_roof_area_m2"] == 26.0
        assert r["roof_fits"] is True

    def test_roof_too_small(self):
        r = calculate_panels(10.0, 550, 2.6, 20)   # needs 19 panels = 49.4 m2
        assert r["roof_fits"] is False
        assert r["roof_utilization_pct"] > 100

    def test_max_capacity_for_roof(self):
        # 80 m2 roof, 2.6 m2 panels -> 30 panels -> 16.5 kW
        assert max_capacity_for_roof(80, 2.6, 550) == 16.5

    def test_invalid_panel(self):
        with pytest.raises(ValueError):
            calculate_panels(5.0, 0, 2.6, 80)


class TestLosses:
    def test_default_pr(self):
        r = calculate_performance_ratio()
        assert 0.75 < r["performance_ratio"] < 0.9

    def test_overrides(self):
        r = calculate_performance_ratio({"shading": 0})
        assert r["components"]["shading"] == 0.0
        assert r["performance_ratio"] > calculate_performance_ratio()["performance_ratio"]

    def test_multiplication_not_addition(self):
        # PR must be the product of (1-loss), not 1 - sum(losses)
        r = calculate_performance_ratio()
        product = math.prod(1 - v / 100 for v in r["components"].values())
        assert r["performance_ratio"] == pytest.approx(product, abs=1e-4)


class TestInverter:
    def test_standard_rating_selected(self):
        r = calculate_inverter(5.5)          # recommended 5.0 -> select 5.0
        assert r["selected_inverter_kw"] == 5.0
        assert r["dc_ac_ratio"] == pytest.approx(1.1)

    def test_dc_ac_never_below_one(self):
        r = calculate_inverter(5.2)
        assert r["dc_ac_ratio"] >= 1.0

    def test_invalid_ratio(self):
        with pytest.raises(ValueError):
            calculate_inverter(5.0, dc_ac_ratio=0.9)


class TestGenerationAndCO2:
    def test_annual_generation(self):
        # 5.5 kW * 4.8 PSH * 365 * 0.82 = 7883 kWh
        g = calculate_annual_generation(5.5, 4.8, 0.82)
        assert g == pytest.approx(7883, rel=0.01)

    def test_co2(self):
        env = calculate_co2_reduction(8000)
        assert env["annual_co2_tonnes"] == pytest.approx(4.96, abs=0.01)
        assert env["lifetime_co2_tonnes"] == pytest.approx(124, abs=0.5)
