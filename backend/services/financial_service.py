"""Standalone financial analysis service (used by /api/calculate/financial)."""

from calculations.financial import calculate_financials


def run_financial_analysis(payload):
    required = ["capacity_kw", "annual_generation_kwh",
                "monthly_consumption", "tariff"]
    for key in required:
        if key not in payload:
            raise ValueError(f"Missing required field: '{key}'")
    result = calculate_financials(
        float(payload["capacity_kw"]),
        float(payload["annual_generation_kwh"]),
        float(payload["monthly_consumption"]),
        float(payload["tariff"]),
        battery_kwh=float(payload.get("battery_kwh", 0.0)),
        discount_rate=(float(payload["discount_rate"])
                       if payload.get("discount_rate") is not None else None),
    )
    if result is None:
        raise ValueError("Capacity and generation must be positive")
    return result
