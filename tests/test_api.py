"""API tests: endpoints, validation and edge cases."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


VALID = {
    "location": "Dhaka", "monthly_consumption": 650, "roof_area": 80,
    "panel_wattage": 550, "tariff": 12.5,
}


class TestReferenceEndpoints:
    def test_locations(self, client):
        rows = client.get("/api/locations").get_json()
        assert len(rows) >= 10
        assert any(r["district"] == "Dhaka" for r in rows)

    def test_panels(self, client):
        rows = client.get("/api/panels").get_json()
        assert all(r["wattage"] > 0 for r in rows)

    def test_tariffs(self, client):
        assert client.get("/api/tariffs").status_code == 200


class TestCalculate:
    def test_valid_calculation(self, client):
        res = client.post("/api/calculate", json=VALID)
        assert res.status_code == 200
        d = res.get_json()
        assert d["panels"]["panel_count"] > 0
        assert d["annual_generation_kwh"] > 0
        assert d["financial"]["simple_payback_years"] is not None
        assert len(d["monthly_generation"]) == 12
        assert len(d["financial"]["cash_flow"]) == 25

    def test_matches_pdf_example(self, client):
        # PDF worked example: 650 kWh, Dhaka (4.8 PSH), 550W panels, 80 m2 roof
        d = client.post("/api/calculate", json=VALID).get_json()
        assert d["recommended_pv_kw"] == pytest.approx(5.5, abs=0.2)
        assert d["panels"]["panel_count"] == 10
        assert d["panels"]["actual_capacity_kw"] == 5.5
        assert d["panels"]["required_roof_area_m2"] == 26.0

    def test_zero_consumption_rejected(self, client):
        bad = dict(VALID, monthly_consumption=0)
        assert client.post("/api/calculate", json=bad).status_code == 400

    def test_negative_values_rejected(self, client):
        bad = dict(VALID, tariff=-5)
        assert client.post("/api/calculate", json=bad).status_code == 400

    def test_missing_location(self, client):
        bad = {k: v for k, v in VALID.items() if k != "location"}
        res = client.post("/api/calculate", json=bad)
        assert res.status_code == 400
        assert "location" in res.get_json()["error"]

    def test_missing_tariff(self, client):
        bad = {k: v for k, v in VALID.items() if k != "tariff"}
        assert client.post("/api/calculate", json=bad).status_code == 400

    def test_invalid_panel_wattage(self, client):
        bad = dict(VALID, panel_wattage=5000)
        assert client.post("/api/calculate", json=bad).status_code == 400

    def test_very_large_roof(self, client):
        big = dict(VALID, roof_area=99999)
        d = client.post("/api/calculate", json=big).get_json()
        assert d["panels"]["roof_fits"] is True

    def test_very_small_roof(self, client):
        small = dict(VALID, roof_area=5)
        d = client.post("/api/calculate", json=small).get_json()
        assert d["panels"]["roof_fits"] is False

    def test_with_battery(self, client):
        with_batt = dict(VALID, battery={"backup_hours": 4, "voltage": 48,
                                         "dod": 0.8, "efficiency": 0.95})
        d = client.post("/api/calculate", json=with_batt).get_json()
        assert d["battery"]["required_capacity_kwh"] > 0
        # battery raises CAPEX -> longer payback
        base = client.post("/api/calculate", json=VALID).get_json()
        assert (d["financial"]["simple_payback_years"]
                > base["financial"]["simple_payback_years"])


class TestReport:
    def test_report_roundtrip(self, client):
        result = client.post("/api/calculate", json=VALID).get_json()
        res = client.post("/api/report", json={"result": result})
        assert res.status_code == 200
        url = res.get_json()["report_url"]
        dl = client.get(url)
        assert dl.status_code == 200
        assert dl.data[:4] == b"%PDF"

    def test_report_requires_result(self, client):
        assert client.post("/api/report", json={}).status_code == 400
