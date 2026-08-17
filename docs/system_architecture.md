# System Architecture

```
Browser (HTML/CSS/JS)
   │  fetch() JSON
   ▼
Flask REST API  ── routes/calculator_routes.py ── /api/calculate, /api/calculate/*
                 ── routes/location_routes.py  ── /api/locations, /api/panels, /api/tariffs
                 ── routes/report_routes.py    ── /api/report
   │
   ▼
Services ── services/solar_service.py      (orchestrates the full pipeline)
        ── services/financial_service.py   (standalone economics)
        ── services/report_service.py      (ReportLab PDF)
   │
   ▼
Engineering engine ── calculations/solar.py     (sizing, yield, CO2)
                   ── calculations/panels.py    (panel count, roof fit)
                   ── calculations/inverter.py  (DC/AC ratio sizing)
                   ── calculations/battery.py   (backup bank)
                   ── calculations/losses.py    (performance ratio)
                   ── calculations/financial.py (payback, NPV, IRR, LCOE)
   │
   ▼
SQLite database (backend/database/solar_data.db)
   seeded from data/*.csv: locations, panels, inverters, tariffs
```

## Request flow (POST /api/calculate)

1. `utils/validators.py` validates and cleans the payload (bounds from `constants.py`)
2. `services/solar_service.py` resolves the district's PSH from SQLite
3. Loss model → PR → required PV size → integer panels → actual capacity
4. Yield, inverter, optional battery, 25-year financials, CO2, recommendations
5. JSON response rendered by `results.js` + `charts.js` (Chart.js)

## Design rules

- No engineering math in `app.py` or in the browser — everything lives in `calculations/`
- All assumptions are constants in `utils/constants.py`, documented in `docs/calculations.md`
- The database seeds itself from CSV on first run; regenerate by deleting the `.db` file
