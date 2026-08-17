"""
Core photovoltaic sizing and energy-yield calculations.

Sizing equation:

    P_PV = E_monthly / (30 * PSH * PR)

where
    E_monthly = monthly energy consumption (kWh)
    PSH       = peak sun hours (h/day)
    PR        = performance ratio (dimensionless)
"""

from utils.constants import (
    DAYS_PER_MONTH, DAYS_PER_YEAR, MONTHLY_PROFILE, MONTH_NAMES,
    GRID_EMISSION_FACTOR_KG_PER_KWH,
)


def calculate_required_pv(monthly_consumption_kwh, peak_sun_hours, performance_ratio):
    """Required DC array size in kW to cover the monthly consumption."""
    if monthly_consumption_kwh <= 0:
        return 0.0
    if peak_sun_hours <= 0 or performance_ratio <= 0:
        raise ValueError("Peak sun hours and performance ratio must be positive")
    return monthly_consumption_kwh / (DAYS_PER_MONTH * peak_sun_hours * performance_ratio)


def calculate_annual_generation(capacity_kw, peak_sun_hours, performance_ratio):
    """Annual AC energy yield in kWh."""
    if capacity_kw <= 0:
        return 0.0
    return capacity_kw * peak_sun_hours * DAYS_PER_YEAR * performance_ratio


def calculate_monthly_generation(capacity_kw, peak_sun_hours, performance_ratio):
    """Monthly AC generation profile (list of 12 dicts, kWh per month)."""
    annual = calculate_annual_generation(capacity_kw, peak_sun_hours, performance_ratio)
    return [
        {"month": MONTH_NAMES[i], "generation_kwh": round(annual * f, 1)}
        for i, f in enumerate(MONTHLY_PROFILE)
    ]


def calculate_co2_reduction(annual_generation_kwh, years=25):
    """CO2 avoided using the documented grid emission factor."""
    annual_kg = annual_generation_kwh * GRID_EMISSION_FACTOR_KG_PER_KWH
    return {
        "emission_factor_kg_per_kwh": GRID_EMISSION_FACTOR_KG_PER_KWH,
        "annual_co2_kg": round(annual_kg, 1),
        "annual_co2_tonnes": round(annual_kg / 1000.0, 2),
        "lifetime_co2_tonnes": round(annual_kg * years / 1000.0, 1),
    }
