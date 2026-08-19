"""
Rainfall anomaly / SPI-lite calculator.
Works on any district-month rainfall CSV: columns = district, year, month, rainfall_mm
"""
import pandas as pd
import numpy as np

def compute_anomaly(df, baseline_years=(1991, 2020)):
    """% of normal and z-score based SPI-lite per district-month."""
    baseline = df[(df.year >= baseline_years[0]) & (df.year <= baseline_years[1])]
    clim = baseline.groupby(["district", "month"])["rainfall_mm"].agg(["mean", "std"]).reset_index()
    clim.columns = ["district", "month", "clim_mean", "clim_std"]

    out = df.merge(clim, on=["district", "month"])
    out["pct_of_normal"] = (out.rainfall_mm / out.clim_mean) * 100
    out["spi_lite"] = (out.rainfall_mm - out.clim_mean) / out.clim_std.replace(0, np.nan)

    def flag(spi):
        if pd.isna(spi): return "no data"
        if spi <= -1.5: return "WARNING"
        if spi <= -1.0: return "WATCH"
        return "normal"
    out["status"] = out.spi_lite.apply(flag)
    return out

if __name__ == "__main__":
    # synthetic test: 30 years baseline + one dry current month for one district
    np.random.seed(1)
    rows = []
    for year in range(1991, 2021):
        rows.append({"district": "Mafeteng", "year": year, "month": 1,
                      "rainfall_mm": np.random.normal(120, 25)})
    rows.append({"district": "Mafeteng", "year": 2026, "month": 1, "rainfall_mm": 40})  # dry Jan
    df = pd.DataFrame(rows)

    result = compute_anomaly(df)
    print(result[result.year == 2026][["district", "year", "month", "rainfall_mm", "pct_of_normal", "spi_lite", "status"]])
