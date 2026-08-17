"""
Financial analysis: CAPEX, savings, payback, NPV, IRR, LCOE, cash flow.

Assumptions (see utils/constants.py):
    - turnkey cost per kWp, battery cost per kWh
    - annual O&M as fraction of CAPEX
    - module degradation per year
    - grid tariff escalation per year
    - discount rate for NPV
    - 25-year project life

Savings are capped at the user's own consumption (self-consumption without
net-metering revenue beyond the bill offset).
"""

from utils.constants import FINANCIAL, DAYS_PER_MONTH, DAYS_PER_YEAR

F = FINANCIAL


def calculate_financials(actual_capacity_kw,
                         annual_generation_kwh,
                         monthly_consumption_kwh,
                         tariff_bdt,
                         battery_kwh=0.0,
                         cost_per_kw=None,
                         discount_rate=None,
                         years=None):
    if actual_capacity_kw <= 0 or annual_generation_kwh <= 0:
        return None

    cost_per_kw = cost_per_kw or F["cost_per_kw_bdt"]
    discount_rate = discount_rate if discount_rate is not None else F["discount_rate"]
    years = years or F["project_life_years"]

    # --- CAPEX ---
    pv_cost = actual_capacity_kw * cost_per_kw
    battery_cost = battery_kwh * F["battery_cost_per_kwh_bdt"]
    capex = pv_cost + battery_cost

    # --- Year-1 savings (capped at own consumption) ---
    annual_consumption = monthly_consumption_kwh * 12.0
    useful_generation = min(annual_generation_kwh, annual_consumption)
    annual_savings = useful_generation * tariff_bdt
    annual_maintenance = F["maintenance_pct"] * capex
    net_annual_benefit = annual_savings - annual_maintenance

    simple_payback = capex / net_annual_benefit if net_annual_benefit > 0 else None

    # --- 25-year cash flow with degradation + tariff escalation ---
    cash_flows = [-capex]
    rows = []
    cumulative = -capex
    discounted_cumulative = -capex
    discounted_payback = None
    npv = -capex
    discounted_energy = 0.0
    discounted_costs = capex

    for year in range(1, years + 1):
        generation = useful_generation * (1 - F["degradation_pct"]) ** (year - 1)
        tariff = tariff_bdt * (1 + F["tariff_escalation_pct"]) ** (year - 1)
        savings = generation * tariff
        net = savings - annual_maintenance
        cash_flows.append(net)
        cumulative += net

        df = 1 / (1 + discount_rate) ** year
        npv += net * df
        discounted_costs += annual_maintenance * df
        discounted_energy += generation * df
        discounted_cumulative += net * df

        if discounted_payback is None and discounted_cumulative >= 0:
            discounted_payback = year

        rows.append({
            "year": year,
            "generation_kwh": round(generation, 0),
            "tariff_bdt": round(tariff, 2),
            "savings_bdt": round(savings, 0),
            "net_benefit_bdt": round(net, 0),
            "cumulative_bdt": round(cumulative, 0),
        })

    irr = _irr(cash_flows)
    lcoe = discounted_costs / discounted_energy if discounted_energy > 0 else None

    return {
        "cost_per_kw_bdt": cost_per_kw,
        "pv_cost_bdt": round(pv_cost, 0),
        "battery_cost_bdt": round(battery_cost, 0),
        "initial_investment_bdt": round(capex, 0),
        "annual_savings_bdt": round(annual_savings, 0),
        "annual_maintenance_bdt": round(annual_maintenance, 0),
        "net_annual_benefit_bdt": round(net_annual_benefit, 0),
        "simple_payback_years": round(simple_payback, 1) if simple_payback else None,
        "discounted_payback_years": discounted_payback,
        "npv_bdt": round(npv, 0),
        "irr_pct": round(irr * 100, 1) if irr is not None else None,
        "lcoe_bdt_per_kwh": round(lcoe, 2) if lcoe else None,
        "discount_rate": discount_rate,
        "project_life_years": years,
        "cash_flow": rows,
    }


def _irr(cash_flows, lo=-0.99, hi=10.0, tol=1e-6, max_iter=200):
    """Internal rate of return via bisection on NPV(r). Returns None if no root."""
    def npv(rate):
        return sum(cf / (1 + rate) ** i for i, cf in enumerate(cash_flows))

    f_lo, f_hi = npv(lo), npv(hi)
    if f_lo * f_hi > 0:
        return None
    for _ in range(max_iter):
        mid = (lo + hi) / 2
        f_mid = npv(mid)
        if abs(f_mid) < tol:
            return mid
        if f_lo * f_mid < 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2
