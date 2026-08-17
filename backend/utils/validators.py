"""Input validation for API requests. Raises ValueError with a clear message."""

from utils.constants import LIMITS


def _require(payload, key):
    if key not in payload or payload[key] is None:
        raise ValueError(f"Missing required field: '{key}'")
    return payload[key]


def _bounded(value, key, lo, hi):
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"Field '{key}' must be a number, got: {value!r}")
    if not (lo <= v <= hi):
        raise ValueError(f"Field '{key}' must be between {lo} and {hi}, got {v}")
    return v


def validate_calculation_input(payload):
    """Validate the POST /api/calculate payload. Returns a clean dict."""
    if not isinstance(payload, dict):
        raise ValueError("Request body must be a JSON object")

    clean = {}
    clean["location"] = str(_require(payload, "location")).strip()
    if not clean["location"]:
        raise ValueError("Location must not be empty")

    clean["monthly_consumption"] = _bounded(
        _require(payload, "monthly_consumption"),
        "monthly_consumption", *LIMITS["monthly_consumption_kwh"])
    clean["tariff"] = _bounded(
        _require(payload, "tariff"), "tariff", *LIMITS["tariff_bdt"])
    clean["roof_area"] = _bounded(
        _require(payload, "roof_area"), "roof_area", *LIMITS["roof_area_m2"])
    clean["panel_wattage"] = _bounded(
        _require(payload, "panel_wattage"),
        "panel_wattage", *LIMITS["panel_wattage_w"])

    # Optional fields with defaults
    clean["peak_sun_hours"] = _bounded(
        payload.get("peak_sun_hours", 4.8), "peak_sun_hours",
        *LIMITS["peak_sun_hours"])
    clean["panel_area"] = _bounded(
        payload.get("panel_area", 2.6), "panel_area", *LIMITS["panel_area_m2"])

    losses = payload.get("losses") or {}
    if not isinstance(losses, dict):
        raise ValueError("'losses' must be an object of percentage values")
    clean["losses"] = {}
    for k, v in losses.items():
        lv = float(v)
        if not (0.0 <= lv < 90.0):
            raise ValueError(f"Loss '{k}' must be between 0 and 90 percent")
        clean["losses"][k] = lv

    # Optional battery block
    batt = payload.get("battery")
    if batt:
        clean["battery"] = {
            "backup_hours": float(batt.get("backup_hours", 4.0)),
            "voltage": float(batt.get("voltage", 48.0)),
            "dod": float(batt.get("dod", 0.80)),
            "efficiency": float(batt.get("efficiency", 0.95)),
        }
    else:
        clean["battery"] = None

    return clean
