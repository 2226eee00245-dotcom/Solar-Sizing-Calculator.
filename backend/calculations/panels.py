"""
Panel count, installed capacity and roof-area analysis.

    N        = ceil(P_PV * 1000 / P_panel)
    P_actual = N * P_panel / 1000          (kW)

The distinction between the *required* size (from the energy balance) and the
*actual* installed size (an integer number of panels) is always reported.
"""

import math


def calculate_panels(required_pv_kw, panel_wattage, panel_area_m2, roof_area_m2):
    if panel_wattage <= 0:
        raise ValueError("Panel wattage must be positive")
    if panel_area_m2 <= 0:
        raise ValueError("Panel area must be positive")

    count = math.ceil(required_pv_kw * 1000.0 / panel_wattage) if required_pv_kw > 0 else 0
    actual_capacity_kw = count * panel_wattage / 1000.0
    required_roof_area = count * panel_area_m2

    return {
        "panel_count": count,
        "panel_wattage_w": panel_wattage,
        "actual_capacity_kw": round(actual_capacity_kw, 2),
        "required_roof_area_m2": round(required_roof_area, 1),
        "available_roof_area_m2": round(roof_area_m2, 1),
        "roof_fits": required_roof_area <= roof_area_m2,
        "roof_utilization_pct": round(100.0 * required_roof_area / roof_area_m2, 1)
        if roof_area_m2 > 0 else 0.0,
    }


def max_capacity_for_roof(roof_area_m2, panel_area_m2, panel_wattage):
    """Largest system (kW) that physically fits on the available roof."""
    if panel_area_m2 <= 0 or panel_wattage <= 0:
        return 0.0
    max_panels = int(roof_area_m2 // panel_area_m2)
    return round(max_panels * panel_wattage / 1000.0, 2)
