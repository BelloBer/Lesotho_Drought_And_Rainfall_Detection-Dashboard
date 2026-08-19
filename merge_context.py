"""
Merges rainfall anomaly flags (CHIRPS-based) with NASA POWER's
temperature/humidity context, for the 2020-2026 period they overlap.
"""
import pandas as pd

def merge_anomalies_with_power(anomalies_path, power_path):
    anomalies = pd.read_csv(anomalies_path)
    power = pd.read_csv(power_path)

    merged = anomalies.merge(
        power[["district", "year", "month", "temp_c", "humidity_pct"]],
        on=["district", "year", "month"],
        how="left",  # keep all anomaly rows even if POWER data is missing for some
    )
    return merged


if __name__ == "__main__":
    # Offline test with synthetic data matching both real schemas
    import io
    anomalies_csv = """district,year,month,rainfall_mm,clim_mean,clim_std,pct_of_normal,spi_lite,status
Berea,2025,1,91.57,124.41,11.42,73.61,-2.88,WARNING
Maseru,2025,1,82.03,117.64,34.55,69.73,-1.03,WATCH
"""
    power_csv = """district,year,month,rainfall_mm,temp_c,humidity_pct
Berea,2025,1,89.38,24.5,55.2
Maseru,2025,1,82.03,26.1,50.8
"""
    anomalies = pd.read_csv(io.StringIO(anomalies_csv))
    power = pd.read_csv(io.StringIO(power_csv))
    merged = anomalies.merge(
        power[["district", "year", "month", "temp_c", "humidity_pct"]],
        on=["district", "year", "month"], how="left",
    )
    print("Merged context:")
    print(merged[["district", "year", "month", "status", "spi_lite", "temp_c", "humidity_pct"]])
