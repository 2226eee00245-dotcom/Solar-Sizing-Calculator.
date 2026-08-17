"""
Engineering constants and default design assumptions.

Every value here is a documented assumption used by the calculation engine.
See docs/calculations.md for the full methodology and sources.
"""

# --- Solar resource ---
DAYS_PER_MONTH = 30.0          # average days per month used in sizing equation
DAYS_PER_YEAR = 365.0

# Monthly solar generation profile for Bangladesh (fraction of annual energy).
# Derived from typical GHI seasonality: high in Mar-May, low in Jun-Aug (monsoon)
# and Dec-Jan. Values sum to 1.0.
MONTHLY_PROFILE = [
    0.072,  # Jan
    0.076,  # Feb
    0.096,  # Mar
    0.100,  # Apr
    0.098,  # May
    0.080,  # Jun
    0.072,  # Jul
    0.074,  # Aug
    0.078,  # Sep
    0.088,  # Oct
    0.084,  # Nov
    0.082,  # Dec
]
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# --- Default loss assumptions (fractions) ---
DEFAULT_LOSSES = {
    "temperature": 0.03,     # thermal derating at local cell temperatures
    "shading": 0.05,         # near/far shading obstacles
    "soiling": 0.03,         # dust and soiling between cleanings
    "inverter": 0.03,        # 1 - inverter efficiency (97%)
    "dc_cable": 0.01,        # DC wiring voltage drop
    "ac_cable": 0.01,        # AC wiring losses
    "mismatch": 0.02,        # module mismatch / string losses
    "availability": 0.01,    # downtime, grid outages for export
}

# --- Inverter sizing ---
DEFAULT_DC_AC_RATIO = 1.10   # PV array oversizing relative to inverter AC rating
# Standard inverter AC ratings available on the Bangladesh market (kW)
STANDARD_INVERTER_KW = [1.0, 1.5, 2.0, 3.0, 3.6, 4.0, 5.0, 6.0, 8.0,
                        10.0, 12.0, 15.0, 20.0, 25.0, 30.0]

# --- Battery defaults ---
DEFAULT_BATTERY = {
    "voltage": 48.0,          # DC bus voltage (V)
    "dod": 0.80,              # depth of discharge (Li-ion class)
    "efficiency": 0.95,       # round-trip efficiency used for sizing
    "backup_hours": 4.0,      # default autonomy
}

# --- Financial assumptions (Bangladesh, BDT) ---
FINANCIAL = {
    "cost_per_kw_bdt": 90000.0,   # turnkey rooftop PV EPC cost per kWp
    "battery_cost_per_kwh_bdt": 35000.0,  # installed battery cost per kWh
    "maintenance_pct": 0.01,      # annual O&M as fraction of CAPEX
    "degradation_pct": 0.005,     # annual module degradation
    "tariff_escalation_pct": 0.03,  # annual grid tariff escalation
    "discount_rate": 0.08,        # discount rate for NPV
    "project_life_years": 25,
}

# --- Environment ---
# Bangladesh grid emission factor (kg CO2 per kWh).
# Order-of-magnitude consistent with published national grid factors
# (gas-heavy generation mix). Documented in docs/methodology.md.
GRID_EMISSION_FACTOR_KG_PER_KWH = 0.62

# Physical sanity limits used by the validators
LIMITS = {
    "monthly_consumption_kwh": (1.0, 100000.0),
    "tariff_bdt": (0.5, 100.0),
    "roof_area_m2": (2.0, 100000.0),
    "peak_sun_hours": (1.0, 9.0),
    "panel_wattage_w": (50.0, 800.0),
    "panel_area_m2": (0.5, 5.0),
}
