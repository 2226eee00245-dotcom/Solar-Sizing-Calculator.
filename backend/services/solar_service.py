"""Orchestrates the full engineering calculation pipeline."""

from calculations import solar, panels, inverter, battery, losses
from calculations.financial import calculate_financials
from database import models


def run_full_calculation(inputs):
    """
    Args:
        inputs: validated dict from utils.validators.validate_calculation_input

    Returns:
        Complete result payload for the results dashboard / PDF report.
    """
    location_name = inputs["location"]
    location = models.get_location(location_name)
    psh = inputs["peak_sun_hours"]
    if inputs.get("use_location_psh", True) and location:
        psh = location["peak_sun_hours"]

    # 1. Loss model -> performance ratio
    loss_result = losses.calculate_performance_ratio(inputs.get("losses"))
    pr = loss_result["performance_ratio"]

    # 2. Required PV size from the energy balance
    required_pv_kw = solar.calculate_required_pv(
        inputs["monthly_consumption"], psh, pr)

    # 3. Panels: integer count, actual capacity, roof fit
    panel_result = panels.calculate_panels(
        required_pv_kw, inputs["panel_wattage"], inputs["panel_area"],
        inputs["roof_area"])
    actual_kw = panel_result["actual_capacity_kw"]
    panel_result["max_capacity_for_roof_kw"] = panels.max_capacity_for_roof(
        inputs["roof_area"], inputs["panel_area"], inputs["panel_wattage"])

    # 4. Energy yield on the ACTUAL installed capacity
    annual_generation = solar.calculate_annual_generation(actual_kw, psh, pr)
    monthly_generation = solar.calculate_monthly_generation(actual_kw, psh, pr)

    # 5. Inverter
    inverter_result = inverter.calculate_inverter(actual_kw)
    match = models.query_one(
        "SELECT manufacturer, model, efficiency FROM inverters "
        "WHERE capacity_kw >= ? ORDER BY capacity_kw LIMIT 1",
        (inverter_result["selected_inverter_kw"],))
    if match:
        inverter_result["suggested_model"] = (
            f"{match['manufacturer']} {match['model']}")

    # 6. Optional battery bank
    battery_result = None
    if inputs.get("battery"):
        b = inputs["battery"]
        battery_result = battery.calculate_battery(
            inputs["monthly_consumption"], b["backup_hours"],
            b["voltage"], b["dod"], b["efficiency"])

    # 7. Financials (25-year model)
    financial_result = calculate_financials(
        actual_kw, annual_generation, inputs["monthly_consumption"],
        inputs["tariff"],
        battery_kwh=(battery_result["required_capacity_kwh"]
                     if battery_result else 0.0))

    # 8. Environment
    environment = solar.calculate_co2_reduction(annual_generation)

    return {
        "inputs": {
            "location": location_name,
            "location_data": location,
            "monthly_consumption": inputs["monthly_consumption"],
            "tariff": inputs["tariff"],
            "roof_area": inputs["roof_area"],
            "panel_wattage": inputs["panel_wattage"],
            "panel_area": inputs["panel_area"],
            "peak_sun_hours": psh,
        },
        "losses": loss_result,
        "recommended_pv_kw": round(required_pv_kw, 2),
        "panels": panel_result,
        "annual_generation_kwh": round(annual_generation, 0),
        "monthly_generation": monthly_generation,
        "performance_ratio": pr,
        "inverter": inverter_result,
        "battery": battery_result,
        "financial": financial_result,
        "environment": environment,
        "recommendations": _build_recommendations(
            panel_result, inverter_result, loss_result, financial_result),
    }


def _build_recommendations(panel_result, inverter_result, loss_result, financial):
    recs = []
    if not panel_result["roof_fits"]:
        recs.append(
            "The required array exceeds the available roof area. Consider "
            "higher-wattage/higher-efficiency panels, or size the system to "
            f"the roof maximum of {panel_result['max_capacity_for_roof_kw']} kW.")
    else:
        util = panel_result["roof_utilization_pct"]
        if util > 80:
            recs.append(
                f"Roof utilization is high ({util}%). Verify structural "
                "clearances, walkways and access paths before installation.")
        elif util < 40:
            recs.append(
                f"Only {util}% of the roof is used. There is headroom to "
                "oversize the array for future consumption growth.")
    if inverter_result["dc_ac_ratio"] > 1.3:
        recs.append(
            f"DC/AC ratio is {inverter_result['dc_ac_ratio']}. Consider the "
            "next inverter size up to reduce clipping losses.")
    if loss_result["components"].get("shading", 0) > 8:
        recs.append(
            "Shading loss is significant. Survey the site for obstructions "
            "and consider module-level power electronics (optimizers).")
    if financial and financial["simple_payback_years"]:
        if financial["simple_payback_years"] > 10:
            recs.append(
                "Simple payback exceeds 10 years. Review CAPEX quotes and "
                "confirm the applicable tariff slab.")
        else:
            recs.append(
                f"Simple payback of {financial['simple_payback_years']} years "
                "is attractive against a 25-year system life.")
    if not recs:
        recs.append("The design is well balanced. Proceed to a structural "
                    "roof assessment and a detailed shading survey.")
    return recs
