# Lesotho Drought/Rainfall Early-Warning Dashboard

**Project Outline, Methodology & Findings**
*Last updated: August 2026*

---

## 1. Motivation

Southern Africa is heading into a strengthening El Niño event for the 2026-27
season. Sea surface temperatures in the Niño 3.4 region are running well
above average, with expert panels describing conditions as firmly
established and continuing to strengthen. Historically, El Niño events bring
below-average rainfall to Southern Africa during the October-planting to
April-harvest window, with maize — the region's dominant staple — especially
vulnerable during its critical development window.

Lesotho is particularly exposed: smallholder rain-fed agriculture is a major
share of livelihoods, and the country's other major economic lever (water
exports to South Africa via the Lesotho Highlands Water Project) is also
rainfall-dependent.

Two consecutive La Niña years mean the country enters this event with
better-than-usual soil moisture and groundwater reserves — but heat and
delayed rainfall can strip that buffer quickly, and the risk compounds going
into 2027.

## 2. Objective

Build a data-driven early-warning system that flags rainfall deficit at the
district level, ahead of and independent from official bulletins, using
free and open data sources — with a bias toward mitigation and information
access over monetization.

**Phase 1 scope** (this document): rainfall/drought early-warning dashboard
for Lesotho's 10 districts. Later-phase ideas (satellite crop-stress
modelling, IoT ground sensors, farmer SMS alerts) were scoped in early
planning but are not part of the current build.

## 3. Data Sources

| Source | Role | Coverage | Notes |
|---|---|---|---|
| **CHIRPS** (UCSB Climate Hazards Center, via Google Earth Engine) | Primary rainfall signal | Daily, 1991-2026 | ~5km resolution gridded rainfall estimate |
| **NASA POWER** | Supplementary temperature/humidity context | Daily, 2020-2026 | Free REST API, no auth; ~50km resolution (adjacent districts can share a grid cell) |
| **geoBoundaries** | District (ADM1) boundary polygons | Static | Free, open, versioned administrative boundaries |
| **FEWS NET** | Qualitative context (not yet automated) | Bulletins | Narrative reports; planned as manual annotation layer, not a data feed |

## 4. Methodology

### 4.1 Spatial reference
District boundaries fetched from geoBoundaries (`LSO`, `ADM1` level) —
10 districts. District centroid coordinates are used for NASA POWER's
point-based API and for Power BI's map visual.

### 4.2 Rainfall extraction
CHIRPS daily precipitation pulled via Google Earth Engine, spatially
averaged (`reduceRegions`, mean reducer) over each district polygon, then
aggregated locally from daily to monthly totals.

### 4.3 Climatological baseline
**1991-2020** was chosen deliberately as the baseline window — this is the
standard WMO 30-year climate normal, and it excludes 2021-2026 so the
baseline isn't contaminated by the same recent years being evaluated
against it.

### 4.4 Anomaly / drought index ("SPI-lite")
For each district-month:

```
clim_mean, clim_std = mean and std. dev. of that calendar month's
                       rainfall across the 1991-2020 baseline

pct_of_normal = (rainfall / clim_mean) x 100
spi_lite       = (rainfall - clim_mean) / clim_std
```

Flagging thresholds:
- `spi_lite <= -1.5` → **WARNING**
- `spi_lite <= -1.0` → **WATCH**
- otherwise → normal

This mirrors the standard meteorological Standardized Precipitation Index
(SPI) methodology used by FEWS NET and national met services, making
results broadly comparable to official reporting.

**Known limitation:** naturally low-variance months (e.g. deep dry-season
months with a small `clim_std`) can produce inflated SPI magnitudes that
don't reflect real conditions. Any score with |SPI| > ~3 should be
spot-checked against `clim_std` and, ideally, cross-referenced against
external reporting before being treated as either a strong signal or an
artifact — a high magnitude alone doesn't tell you which. (See Section 7:
a +6.86 SPI event was investigated this way and confirmed as a genuine
extreme-rainfall event, not noise.)

### 4.5 Compound risk scoring
Rainfall deficit alone doesn't capture full agricultural stress — heat
accelerates soil moisture loss on top of a rainfall shortfall. A compound
score weights dry months more heavily when they're also hot:

```
RiskScoreRow = |spi_lite| x (1.3 if temp_c > 22°C else 1.0)
```

## 5. Technical Architecture

```
CHIRPS (Earth Engine) ──┐
                         ├──▶ Cloud/local ingestion ──▶ SPI/anomaly calc ──▶ Power BI dashboard
NASA POWER (REST API) ──┘
```

**Stack:** Python (pandas, ee/Earth Engine API), Google Earth Engine,
Power BI (Power Query M, DAX), geoBoundaries API.

**Data model (Power BI):** star schema — `FactRainfall` (district-month
grain: rainfall, climatology, SPI, status, temp, humidity) related to
`DimDistrict` (district names + centroid coordinates) and `DimDate`
(continuous Jan 1991-Dec 2026 calendar with a sortable `YearMonth` key).

**Pipeline scripts:**
- `fetch_district_boundaries.py` — pulls ADM1 polygons from geoBoundaries
- `chirps_extract.py` — Earth Engine extraction, daily district-level rainfall
- `chirps_to_monthly.py` — cleans/aggregates the raw Earth Engine export
- `nasa_power_extract.py` — pulls and parses NASA POWER temp/humidity/rainfall
- `spi_calculator.py` — core anomaly/SPI/flagging logic
- `merge_context.py` — joins anomaly output with NASA POWER context

## 6. Implementation Notes (issues encountered & resolved)

Documented here since several are non-obvious and worth remembering if the
pipeline is rebuilt or extended:

- **Earth Engine project registration (403 errors):** a Cloud project must
  be registered *through Earth Engine's own flow*
  (`code.earthengine.google.com/register`), not just created in plain
  Cloud Console — and even then, the specific Earth Engine API sometimes
  needs registering per-project via
  `console.cloud.google.com/earth-engine/configuration?project=...`.
- **`geemap.geojson_to_ee` unavailable:** resolved by building the
  `ee.FeatureCollection` directly from parsed GeoJSON using core `ee`
  calls, avoiding a geemap version dependency.
- **Truncated GeoJSON download:** an interrupted/incomplete download
  produced a file that failed to parse; fixed by re-running the fetch and
  confirming file size/feature count.
- **Baseline mismatch:** an early provisional run compared 2025-2026
  against a 2020-2024 baseline that itself included mostly wet La Niña
  years, producing an unrealistic "every district flagged" result. Fixed
  by pulling the full 1991-2020 history for a proper climate normal.
- **Power BI Map visual disabled after adding Legend:** a known Bing Maps
  service re-trigger; resolved via a full Power BI Desktop restart.
- **"Error fetching data for this visual" on Compound Risk Score in Bubble
  Size:** root cause was `temp_c` being auto-typed as **text** rather than
  decimal by Power Query (likely due to a long run of blank values before
  2020 in the type-detection sample). Fixed by explicitly setting the
  column type to Decimal Number.
- **Table double-counting temp/humidity:** a table missing `year`/`month`
  columns silently summed multiple months' readings into one row,
  producing impossible values (e.g. 173% humidity). Fixed by including
  `year`/`month` so each row is a unique district-month.

## 7. Findings (as of the current data pull)

Evaluating 2025-2026 (190 district-months) against the 1991-2020 baseline:

- **2 districts currently at WARNING, 6 at WATCH**, out of 10 total.
- **Mean SPI across the period is +1.34** — i.e., the two-year window is
  *not*, on average, unusually dry. The 25th percentile sits near zero,
  meaning roughly three-quarters of all district-months have been
  near-normal to wet.
- **The dry signal is real but localized**, not a broad, country-wide
  drought — consistent with the pre-El Niño soil moisture buffer from
  recent La Niña years holding up so far in most districts.
- **Quthing and Qacha's Nek stand out as the highest-priority districts**:
  both reach WARNING severity, and Quthing's flagged month also combines
  high temperature (22.8°C) with the lowest humidity in the flagged set
  (48.2%) — a genuine compounding heat+dryness signal, not just a rainfall
  deficit in isolation.
- **Maseru's May WATCH flag is likely not meaningful** — it falls in the
  naturally low-rainfall dry season, where a small climatological standard
  deviation inflates the SPI score without reflecting real agricultural
  stress.
- **A maximum SPI of +6.86 (March 2025) was investigated as a possible
  artifact and confirmed as a real event, not a calculation error.** Seven
  of Lesotho's 10 districts show 260-330% of normal rainfall in the same
  month — far too widespread and consistent to be small-`clim_std` noise.
  Cross-checked against regional reporting: South Africa's Free State
  province (which borders several of the affected districts directly) was
  in the middle of a documented multi-month flood emergency at the time —
  a disaster response grant was allocated in March 2025 for flooding that
  began in December 2024, with roughly 40 deaths and significant
  infrastructure damage recorded regionally by that point. CHIRPS appears
  to have correctly captured the same weather system's impact on Lesotho.
  **This is a genuine finding, not noise** — and a useful reminder that an
  SPI-based system flags dangerous excess rainfall exactly as reliably as
  it flags drought, which matters for a mitigation-first early-warning
  tool covering both ends of the risk spectrum.

**Bottom line:** the data does not currently support a "Lesotho-wide
drought emergency" narrative. It supports a more precise and more
actionable one — a small number of specific districts (Quthing and
Qacha's Nek foremost) showing early compound dry-stress signals, worth
targeted attention, against an otherwise near-normal backdrop that
included at least one confirmed extreme-wet event (March 2025) rather
than uniform normalcy.

## 8. Current Status & Next Steps

**Done:** end-to-end pipeline from raw satellite/reanalysis data through to
a working Power BI dashboard — map, KPI cards, flagged-districts table,
and a historical trend chart with WATCH/WARNING reference lines.

**Next:**
- Visual polish (colour scheme, layout/styling) — in progress
- Decide a monitoring cadence (weekly/monthly re-pull and refresh)
- Layer in FEWS NET bulletin summaries as manual qualitative annotations
- Consider adding a wet-extreme flag (e.g. SPI >= +1.5) alongside the
  existing dry-side WATCH/WARNING thresholds, now that the March 2025
  event confirms the pipeline reliably detects excess rainfall too
