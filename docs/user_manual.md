# User Manual

## 1. Start

Run `python run.py` and open http://localhost:5000.

## 2. Calculator flow

1. **Location** — pick your district; peak sun hours fill in automatically.
   Untick "Use location database" to enter your own measured PSH.
2. **Electricity** — average monthly consumption (kWh) and your tariff
   (BDT/kWh). Optionally pick a slab from the tariff database.
3. **Roof details** — length × width and usable fraction; the available area
   preview updates live.
4. **Solar panel** — pick a panel from the database to auto-fill wattage,
   efficiency and area, or enter your own.
5. **System parameters** — the eight loss components (defaults are sensible
   for a typical Bangladesh rooftop). Watch the combined performance ratio.
   Optionally enable battery backup sizing.
6. **Review & calculate** — confirm the summary and run the engine.

## 3. Results dashboard

- Headline: recommended system size, required roof area, performance ratio
- Annual generation, savings, payback
- Charts: monthly generation, monthly savings, 25-year cash flow, CO₂
- System design table (required vs. actual capacity, inverter, battery)
- Loss breakdown and engineering recommendations

## 4. PDF report

Click **Generate Engineering Report (PDF)** on the results page. The 12-section
report downloads from the server.

## 5. Tips

- If the array doesn't fit, try higher-wattage panels or reduce consumption target.
- Battery backup raises CAPEX significantly — compare payback with and without.
- All results are estimates; confirm with a licensed installer before purchase.
