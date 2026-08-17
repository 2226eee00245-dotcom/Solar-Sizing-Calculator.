# Methodology & Data Sources

## Solar resource

District peak-sun-hour values (4.2–5.1 h/day) are representative averages for
Bangladesh, consistent with publicly available global solar atlas data for the
region. They are seed data in `data/locations.csv` and can be replaced with
NASA POWER or Global Solar Atlas measurements per site.

## Monthly generation profile

Fixed seasonal fractions reflecting Bangladesh's climate: peak in the
pre-monsoon months (Mar–May), dip during the monsoon (Jun–Aug). Fractions sum
to 1.0 and are defined in `backend/utils/constants.py`.

## Emission factor

0.62 kg CO2/kWh, representative of Bangladesh's gas-heavy grid mix. Kept as a
single documented constant so it can be updated when official national factors
are revised.

## Financial assumptions

| Parameter | Value | Rationale |
|---|---|---|
| EPC cost | ৳90,000/kWp | Typical residential rooftop turnkey pricing |
| Battery cost | ৳35,000/kWh | Installed lithium-class storage |
| O&M | 1% of CAPEX/yr | Cleaning, inspection, minor repairs |
| Degradation | 0.5%/yr | Modern mono PERC/N-type modules |
| Tariff escalation | 3%/yr | Historical retail tariff trend |
| Discount rate | 8% | Typical cost of capital |
| Project life | 25 yr | Standard module performance warranty |

## Validation approach

- Hand-calculated reference cases encoded as pytest tests
- Edge cases: zero/negative consumption, extreme roofs, invalid wattage, missing fields
- Conservation checks: monthly profile sums to annual generation; savings never exceed consumption value

## Known limitations

See README — simplified geometry, fixed seasonal profile, indicative costs,
no structural assessment.
