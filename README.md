# Lesotho Drought/Rainfall Early-Warning Dashboard

A data pipeline and Power BI dashboard that flags rainfall deficit across
Lesotho's 10 districts, built in response to the 2026-27 El Niño outlook for
Southern Africa. Combines satellite rainfall data, reanalysis climate data,
and a standard meteorological drought index (SPI) to surface which
districts are showing real, statistically meaningful dry-season stress —
not just raw rainfall numbers.

📄 **Full methodology, architecture, and current findings:** see
[`PROJECT_OUTLINE.md`](./PROJECT_OUTLINE.md)

## What it does

- Pulls 35 years (1991-2026) of daily rainfall per district from **CHIRPS**
  via Google Earth Engine
- Pulls supplementary temperature/humidity from **NASA POWER**
- Computes a Standardized Precipitation Index (SPI) against a proper
  1991-2020 climate baseline
- Flags each district-month as `normal`, `WATCH`, or `WARNING`
- Layers in a compound risk score that weights dry months more heavily when
  they're also unusually hot
- Feeds it all into a Power BI dashboard: map, KPI cards, a flagged-districts
  table, and a historical trend chart

## Prerequisites

```bash
pip install requests pandas geopandas earthengine-api
```

- A free Google account with [Earth Engine access](https://code.earthengine.google.com/register) (one-time setup)
- Power BI Desktop (for the dashboard itself)

## Quick start

Run these in order:

```bash
python3 fetch_district_boundaries.py   # -> lesotho_districts.geojson
python3 chirps_extract.py              # -> exports to Google Drive via Earth Engine
python3 run_transform.py               # -> chirps_monthly.csv
python3 anomalies.py                   # -> lesotho_rainfall_anomalies.csv
```

Then, separately, pull NASA POWER context and merge it in:

```python
from nasa_power_extract import pull_all_districts
pull_all_districts(start="20200101", end="20260801").to_csv("nasa_power_monthly.csv", index=False)

from merge_context import merge_anomalies_with_power
merged = merge_anomalies_with_power("lesotho_rainfall_anomalies.csv", "nasa_power_monthly.csv")
merged.to_csv("lesotho_full_context.csv", index=False)
```

`lesotho_full_context.csv` is what the Power BI dashboard is built on.

## Project structure

```
fetch_district_boundaries.py   # District (ADM1) boundary polygons from geoBoundaries
chirps_extract.py              # CHIRPS rainfall extraction via Earth Engine
chirps_to_monthly.py           # Cleans/aggregates the raw Earth Engine export
run_transform.py               # Runner for chirps_to_monthly.py
nasa_power_extract.py          # NASA POWER temperature/humidity/rainfall pull
spi_calculator.py              # Core SPI/anomaly/flagging logic
merge_context.py               # Joins anomaly output with NASA POWER context
check_district_names.py        # Sanity check: district names match across files
dim_district.m / dim_date.m    # Power Query M code for the Power BI star schema
PROJECT_OUTLINE.md             # Full methodology, findings, and implementation notes
```

## Current status

Pipeline is working end-to-end with real data. Dashboard has a working map,
KPI cards, flagged-districts table, and trend chart. See
[`PROJECT_OUTLINE.md`](./PROJECT_OUTLINE.md) for the latest findings and
what's still in progress (visual styling, outlier validation, monitoring
cadence).

## Notes on data & methodology

- Baseline is **1991-2020** (the standard WMO 30-year climate normal),
  deliberately excluding recent years so it isn't contaminated by the same
  anomalies being measured against it.
- CHIRPS resolution is ~5km; NASA POWER is coarser (~50km), so adjacent
  low-lying districts can occasionally show identical temperature/humidity
  readings — expected, not a bug.
- SPI scores with |SPI| > ~3 should be treated with caution and
  cross-checked against `clim_std` — very low-variance months can produce
  inflated scores that don't reflect real conditions.
