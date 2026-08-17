"""Tests for the financial model."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from calculations.financial import calculate_financials, _irr


BASE = dict(actual_capacity_kw=5.5, annual_generation_kwh=7945,
            monthly_consumption_kwh=650, tariff_bdt=12.5)


class TestFinancials:
    def test_capex(self):
        f = calculate_financials(**BASE)
        assert f["pv_cost_bdt"] == 5.5 * 90000
        assert f["initial_investment_bdt"] == f["pv_cost_bdt"]

    def test_battery_adds_cost(self):
        with_batt = calculate_financials(**BASE, battery_kwh=5.0)
        assert with_batt["initial_investment_bdt"] > calculate_financials(**BASE)["initial_investment_bdt"]

    def test_annual_savings_capped_by_consumption(self):
        # generation 7945 kWh > consumption 7800 kWh -> savings on 7800
        f = calculate_financials(**BASE)
        assert f["annual_savings_bdt"] == pytest.approx(7800 * 12.5)

    def test_payback_and_irr_positive(self):
        f = calculate_financials(**BASE)
        assert 4 < f["simple_payback_years"] < 8
        assert f["irr_pct"] > 8  # above the discount rate
        assert f["npv_bdt"] > 0

    def test_lcoe_reasonable(self):
        f = calculate_financials(**BASE)
        assert 3 < f["lcoe_bdt_per_kwh"] < 12

    def test_cash_flow_length_and_degradation(self):
        f = calculate_financials(**BASE)
        assert len(f["cash_flow"]) == 25
        y1, y25 = f["cash_flow"][0], f["cash_flow"][24]
        assert y25["generation_kwh"] < y1["generation_kwh"]
        assert y25["tariff_bdt"] > y1["tariff_bdt"]

    def test_invalid_system_returns_none(self):
        assert calculate_financials(0, 0, 650, 12.5) is None

    def test_irr_bisection(self):
        cfs = [-100, 60, 60, 60]
        r = _irr(cfs)
        assert r == pytest.approx(0.363, abs=0.01)
        assert _irr([-100, -10, -10]) is None  # all-negative flows: no root
