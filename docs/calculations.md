# Calculation Methodology

All formulas and assumptions used by the engineering engine.

## 1. PV sizing

```
P_PV = E_monthly / (30 × PSH × PR)
```

- `E_monthly` — monthly energy consumption (kWh)
- `PSH` — peak sun hours for the district (h/day), from the locations database
- `PR` — performance ratio from the loss model

## 2. Panels

```
N        = ceil(P_PV × 1000 / P_panel)
P_actual = N × P_panel / 1000        (kW)
A_roof   = N × A_panel               (m²)
```

Required (energy balance) and actual (integer panels) capacities are reported separately.

## 3. Loss model

```
PR = ∏ (1 − loss_i)
```

| Component | Default |
|---|---|
| Temperature | 3% |
| Shading | 5% |
| Soiling | 3% |
| Inverter | 3% |
| DC cable | 1% |
| AC cable | 1% |
| Mismatch | 2% |
| Availability | 1% |

Default PR ≈ 0.82.

## 4. Energy yield

```
E_annual  = P_actual × PSH × 365 × PR
E_month(m) = E_annual × profile(m)
```

The monthly profile is a Bangladesh seasonal average (monsoon dip Jun–Aug).

## 5. Inverter

Target DC/AC ratio 1.10; select the smallest standard rating that keeps the
ratio ≥ 1.0. Standard ratings: 1, 1.5, 2, 3, 3.6, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30 kW.

## 6. Battery (optional)

```
E_backup = E_daily × backup_hours / 24
C_Wh     = E_backup × 1000 / (DoD × η_battery)
C_Ah     = C_Wh / V_bus
```

Defaults: 48 V, 80% DoD, 95% efficiency. Bank rounded up to 100 Ah blocks.

## 7. Financial model

```
CAPEX      = P_actual × 90,000 BDT/kW  (+ 35,000 BDT/kWh battery)
O&M        = 1% × CAPEX per year
Savings(y) = min(E_y, E_consumption) × tariff_y
E_y        = E_1 × (1 − 0.005)^(y−1)          (degradation)
tariff_y   = tariff_1 × (1 + 0.03)^(y−1)      (escalation)
NPV        = Σ net_y / (1 + 0.08)^y − CAPEX
IRR        = r such that NPV(r) = 0           (bisection)
LCOE       = discounted costs / discounted energy
```

Project life: 25 years. Savings capped at own consumption (no export revenue).

## 8. Environment

```
CO2_annual = E_annual × 0.62 kg/kWh
```

Grid emission factor representative of Bangladesh's gas-dominated mix.

## Validation

The pytest suite verifies known-value hand calculations (e.g. 600 kWh/month,
PSH 4.8, PR 0.8 → 5.21 kW), integer panel rounding (5.23 kW → 10 × 550 W →
5.5 kW), loss multiplication, IRR bisection, and API edge cases (zero/negative
inputs, missing fields, extreme roofs).
