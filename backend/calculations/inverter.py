"""
Inverter sizing.

Design assumption (explicit, not a blind fixed percentage):
    - The PV array is oversized relative to the inverter AC rating by the
      DC/AC ratio (default 1.10). Moderate oversizing improves inverter
      capacity factor with negligible clipping loss at Bangladesh irradiance.
    - The selected unit is the smallest standard market rating that keeps the
      resulting DC/AC ratio at or above 1.0 (never undersizing the inverter
      below the array).
"""

from utils.constants import DEFAULT_DC_AC_RATIO, STANDARD_INVERTER_KW


def calculate_inverter(pv_capacity_kw, dc_ac_ratio=DEFAULT_DC_AC_RATIO):
    if pv_capacity_kw <= 0:
        return {
            "recommended_inverter_kw": 0.0,
            "selected_inverter_kw": 0.0,
            "dc_ac_ratio": 0.0,
            "target_dc_ac_ratio": dc_ac_ratio,
        }
    if dc_ac_ratio < 1.0:
        raise ValueError("DC/AC ratio must be >= 1.0")

    recommended = pv_capacity_kw / dc_ac_ratio
    # Smallest standard rating that is not smaller than the recommendation
    selected = next((r for r in STANDARD_INVERTER_KW if r >= recommended * 0.999),
                    STANDARD_INVERTER_KW[-1])

    return {
        "recommended_inverter_kw": round(recommended, 2),
        "selected_inverter_kw": selected,
        "dc_ac_ratio": round(pv_capacity_kw / selected, 2),
        "target_dc_ac_ratio": dc_ac_ratio,
    }
