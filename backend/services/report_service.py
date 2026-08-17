"""PDF engineering report generation (ReportLab)."""

import os
import time
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_DIR = os.path.join(BASE_DIR, "reports", "generated")

PRIMARY = colors.HexColor("#0d3b66")
ACCENT = colors.HexColor("#f4a71d")
LIGHT = colors.HexColor("#eef4fb")


def _styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("CoverTitle", parent=styles["Title"],
                              fontSize=26, textColor=PRIMARY, spaceAfter=6))
    styles.add(ParagraphStyle("CoverSub", parent=styles["Normal"],
                              fontSize=13, textColor=colors.HexColor("#4a5a6a")))
    styles.add(ParagraphStyle("H1x", parent=styles["Heading1"], fontSize=15,
                              textColor=PRIMARY, spaceBefore=14, spaceAfter=6))
    styles.add(ParagraphStyle("Body", parent=styles["Normal"], fontSize=10.5,
                              leading=14))
    return styles


def _kv_table(rows, widths=(70 * mm, 90 * mm)):
    t = Table(rows, colWidths=list(widths))
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT),
        ("TEXTCOLOR", (0, 0), (0, -1), PRIMARY),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d6e4")),
        ("ROWBACKGROUNDS", (1, 0), (1, -1), [colors.white, LIGHT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def generate_report(result, project_name="Rooftop Solar PV Project"):
    """Build the PDF report from a /api/calculate result payload."""
    os.makedirs(REPORT_DIR, exist_ok=True)
    filename = f"solar_report_{int(time.time())}.pdf"
    path = os.path.join(REPORT_DIR, filename)

    styles = _styles()
    story = []

    inp = result["inputs"]
    p = result["panels"]
    fin = result.get("financial")
    env = result.get("environment")
    inv = result.get("inverter")
    losses = result.get("losses")

    # Cover
    story.append(Spacer(1, 40 * mm))
    story.append(Paragraph("ROOFTOP SOLAR PV", styles["CoverTitle"]))
    story.append(Paragraph("SYSTEM DESIGN REPORT", styles["CoverTitle"]))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(project_name, styles["CoverSub"]))
    story.append(Paragraph(
        f"Location: {inp['location']} &nbsp;|&nbsp; Generated: "
        f"{datetime.now():%d %B %Y, %H:%M}", styles["CoverSub"]))
    story.append(PageBreak())

    def section(title):
        story.append(Paragraph(title, styles["H1x"]))

    # 1-3. Project, site, consumption
    section("1. Project & User Information")
    story.append(_kv_table([
        ["Project", project_name],
        ["Report date", f"{datetime.now():%d %B %Y}"],
        ["Prepared by", "Rooftop Solar Sizing & Analysis Tool"],
    ]))

    section("2. Site Information")
    loc = inp.get("location_data") or {}
    story.append(_kv_table([
        ["District", inp["location"]],
        ["Latitude / Longitude",
         f"{loc.get('latitude', '-')} / {loc.get('longitude', '-')}"],
        ["Available roof area", f"{inp['roof_area']} m2"],
    ]))

    section("3. Energy Consumption")
    story.append(_kv_table([
        ["Monthly consumption", f"{inp['monthly_consumption']} kWh"],
        ["Annual consumption", f"{inp['monthly_consumption'] * 12:,.0f} kWh"],
        ["Electricity tariff", f"BDT {inp['tariff']}/kWh"],
    ]))

    # 4. Solar resource
    section("4. Solar Resource")
    story.append(_kv_table([
        ["Peak sun hours", f"{inp['peak_sun_hours']} h/day"],
        ["Performance ratio", f"{result['performance_ratio']:.2f}"],
    ]))
    if losses:
        rows = [["Loss component", "Value (%)"]]
        for k, v in losses["components"].items():
            rows.append([k.replace("_", " ").title(), f"{v:.1f}"])
        rows.append(["Combined total loss", f"{losses['total_loss_pct']:.1f}"])
        story.append(Spacer(1, 3 * mm))
        story.append(_kv_table(rows))

    # 5-6. PV design & panels
    section("5. PV System Design")
    story.append(_kv_table([
        ["Required PV size (energy balance)", f"{result['recommended_pv_kw']} kW"],
        ["Actual installed capacity", f"{p['actual_capacity_kw']} kW"],
        ["Annual energy generation", f"{result['annual_generation_kwh']:,.0f} kWh"],
    ]))

    section("6. Panel Selection")
    story.append(_kv_table([
        ["Panel wattage", f"{p['panel_wattage_w']} W"],
        ["Number of panels", str(p["panel_count"])],
        ["Area per panel", f"{inp['panel_area']} m2"],
    ]))

    # 7. Inverter
    section("7. Inverter Selection")
    story.append(_kv_table([
        ["Recommended AC capacity", f"{inv['recommended_inverter_kw']} kW"],
        ["Selected rating", f"{inv['selected_inverter_kw']} kW"],
        ["DC/AC ratio", str(inv["dc_ac_ratio"])],
        ["Suggested model", inv.get("suggested_model", "-")],
    ]))

    # 8. Roof analysis
    section("8. Roof Area Analysis")
    story.append(_kv_table([
        ["Required roof area", f"{p['required_roof_area_m2']} m2"],
        ["Available roof area", f"{p['available_roof_area_m2']} m2"],
        ["Roof utilization", f"{p['roof_utilization_pct']}%"],
        ["Array fits on roof", "Yes" if p["roof_fits"] else "No"],
        ["Max capacity for roof", f"{p['max_capacity_for_roof_kw']} kW"],
    ]))

    # 9. Energy generation (monthly table)
    section("9. Energy Generation")
    rows = [["Month", "Generation (kWh)"]]
    for m in result["monthly_generation"]:
        rows.append([m["month"], f"{m['generation_kwh']:,.0f}"])
    story.append(_kv_table(rows, widths=(60 * mm, 60 * mm)))

    # 10. Financial
    section("10. Financial Analysis")
    if fin:
        story.append(_kv_table([
            ["Initial investment", f"BDT {fin['initial_investment_bdt']:,.0f}"],
            ["Annual savings (year 1)", f"BDT {fin['annual_savings_bdt']:,.0f}"],
            ["Annual maintenance", f"BDT {fin['annual_maintenance_bdt']:,.0f}"],
            ["Net annual benefit", f"BDT {fin['net_annual_benefit_bdt']:,.0f}"],
            ["Simple payback", f"{fin['simple_payback_years']} years"],
            ["Discounted payback",
             f"{fin['discounted_payback_years']} years"
             if fin["discounted_payback_years"] else "Beyond project life"],
            ["NPV @ 8%", f"BDT {fin['npv_bdt']:,.0f}"],
            ["IRR", f"{fin['irr_pct']}%"],
            ["LCOE", f"BDT {fin['lcoe_bdt_per_kwh']}/kWh"],
        ]))

    # 11. Environment
    section("11. Environmental Analysis")
    story.append(_kv_table([
        ["Emission factor", f"{env['emission_factor_kg_per_kwh']} kg CO2/kWh"],
        ["Annual CO2 reduction", f"{env['annual_co2_tonnes']} tonnes/year"],
        ["25-year CO2 reduction", f"{env['lifetime_co2_tonnes']} tonnes"],
    ]))

    # 12. Recommendations
    section("12. Engineering Recommendations")
    for rec in result.get("recommendations", []):
        story.append(Paragraph(f"- {rec}", styles["Body"]))
        story.append(Spacer(1, 1.5 * mm))

    doc = SimpleDocTemplate(path, pagesize=A4,
                            leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=18 * mm, bottomMargin=18 * mm,
                            title="Rooftop Solar PV System Design Report")
    doc.build(story)
    return filename
