# Rooftop Solar — Sizing & Analysis

An engineering-grade rooftop PV sizing and analysis web application for Bangladesh.
HTML/CSS/JS frontend · Flask REST API · Python calculation engine · SQLite database · PDF reports.

## Features

- **Guided multi-step calculator** — location, electricity, roof, panel, system parameters
- **Physics-based PV sizing** — `P_PV = E / (30 · PSH · PR)`; required vs. actual installed capacity
- **Component loss model** — 8 loss components combine into the performance ratio
- **Inverter & battery sizing** — DC/AC-ratio inverter selection, optional battery bank
- **25-year financial model** — payback, NPV, IRR, LCOE with degradation and tariff escalation
- **Environmental analysis** — annual and lifetime CO₂ reduction
- **Results dashboard** — Chart.js visualisations (generation, savings, cash flow, CO₂)
- **PDF engineering report** — 12-section design report generated server-side
- **Bangladesh data** — 16 districts, panel/inverter databases, tariff slabs
- **Unit + API tests** — pytest suite covering calculations and edge cases

## Project structure

```
├── frontend/          # HTML pages, CSS, JS (wizard, dashboard, charts)
├── backend/
│   ├── app.py         # Flask application factory
│   ├── routes/        # API blueprints
│   ├── calculations/  # Engineering engine (solar, panels, inverter, battery, losses, financial)
│   ├── database/      # SQLite init + data access
│   ├── services/      # Orchestration, financial, PDF report services
│   └── utils/         # Validators, constants (all assumptions)
├── data/              # CSV seed data (locations, panels, inverters, tariffs)
├── tests/             # pytest: calculations + API edge cases
├── docs/              # Methodology, architecture, user manual
└── run.py             # Entry point
```

## Installation

```bash
pip install -r requirements.txt
python run.py          # http://localhost:5000
```

Or with Docker:

```bash
docker build -t rooftop-solar .
docker run -p 5000:5000 rooftop-solar
```

## API

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/locations` | Solar resource by district |
| GET | `/api/panels` | Panel database |
| GET | `/api/inverters` | Inverter database |
| GET | `/api/tariffs` | Tariff slabs |
| POST | `/api/calculate` | Full system design |
| POST | `/api/calculate/financial` | Standalone financial analysis |
| POST | `/api/calculate/battery` | Standalone battery sizing |
| POST | `/api/report` | Generate PDF report |
| GET | `/api/report/<file>` | Download PDF |

### POST /api/calculate

```json
{
  "location": "Dhaka",
  "monthly_consumption": 650,
  "roof_area": 80,
  "panel_wattage": 550,
  "tariff": 12.5
}
```

returns system size, panel count, roof fit, generation, financials, CO₂ and recommendations.

## Calculation methodology

See [docs/calculations.md](docs/calculations.md) and the in-app **About** page.
Key assumptions live in `backend/utils/constants.py` and are documented there.

## Testing

```bash
python -m pytest tests/ -v
```

Covers known-value verification, zero/negative inputs, extreme roof sizes,
invalid panel wattage, missing fields, and the PDF report round-trip.

## Limitations

- Simplified tilt/azimuth handling (folded into the shading loss input)
- Fixed Bangladesh seasonal generation profile
- Indicative EPC costs — obtain real quotes
- Structural roof assessment out of scope
