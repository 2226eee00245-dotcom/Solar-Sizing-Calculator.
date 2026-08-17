"""
Optional battery bank sizing.

    E_backup  = E_daily * backup_hours / 24
    C_Wh      = E_backup * 1000 / (DoD * eta_battery)
    C_Ah      = C_Wh / V_bus
"""

from utils.constants import DEFAULT_BATTERY, DAYS_PER_MONTH


def calculate_battery(monthly_consumption_kwh,
                      backup_hours=DEFAULT_BATTERY["backup_hours"],
                      voltage=DEFAULT_BATTERY["voltage"],
                      dod=DEFAULT_BATTERY["dod"],
                      efficiency=DEFAULT_BATTERY["efficiency"]):
    if monthly_consumption_kwh <= 0:
        return None
    if not (0 < dod <= 1.0) or not (0 < efficiency <= 1.0):
        raise ValueError("DoD and efficiency must be in (0, 1]")
    if voltage <= 0 or backup_hours <= 0:
        raise ValueError("Battery voltage and backup hours must be positive")

    daily_kwh = monthly_consumption_kwh / DAYS_PER_MONTH
    backup_energy_kwh = daily_kwh * backup_hours / 24.0
    capacity_wh = backup_energy_kwh * 1000.0 / (dod * efficiency)
    capacity_ah = capacity_wh / voltage

    # Practical bank: round up to whole 100 Ah blocks
    import math
    blocks = max(1, math.ceil(capacity_ah / 100.0))

    return {
        "daily_energy_kwh": round(daily_kwh, 2),
        "backup_hours": backup_hours,
        "backup_energy_kwh": round(backup_energy_kwh, 2),
        "required_capacity_wh": round(capacity_wh, 0),
        "required_capacity_kwh": round(capacity_wh / 1000.0, 2),
        "required_capacity_ah": round(capacity_ah, 0),
        "battery_voltage": voltage,
        "depth_of_discharge": dod,
        "recommended_bank": f"{blocks} x {int(voltage)}V 100Ah",
        "usable_bank_kwh": round(blocks * 100 * voltage * dod / 1000.0, 2),
    }
