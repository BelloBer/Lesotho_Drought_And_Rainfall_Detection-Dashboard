"""
NASA POWER extraction, no auth required, free public REST API.
Pulls daily precipitation, temperature, and humidity per district centroid,
then aggregates to monthly values to sit alongside CHIRPS/SPI data.

API docs: https://power.larc.nasa.gov/docs/services/api/temporal/daily/
"""
import requests
import pandas as pd

LESOTHO_DISTRICTS = {
    "Maseru":        (-29.31, 27.48),
    "Berea":         (-29.15, 27.75),
    "Leribe":        (-28.85, 28.05),
    "Butha-Buthe":   (-28.75, 28.25),
    "Mokhotlong":    (-29.29, 29.07),
    "Thaba-Tseka":   (-29.52, 28.61),
    "Qacha's Nek":   (-30.11, 28.68),
    "Quthing":       (-30.40, 27.71),
    "Mohale's Hoek": (-30.15, 27.47),
    "Mafeteng":      (-29.82, 27.24),
}

POWER_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAMETERS = "PRECTOTCORR,T2M,RH2M"  # precip, temp at 2m, relative humidity at 2m


def fetch_power_district(lat, lon, start, end):
    """Hits the live API. start/end format: YYYYMMDD"""
    params = {
        "parameters": PARAMETERS,
        "community": "AG",
        "longitude": lon,
        "latitude": lat,
        "start": start,
        "end": end,
        "format": "JSON",
    }
    resp = requests.get(POWER_URL, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def parse_power_response(district, response_json):
    """Turns NASA POWER's nested JSON into a tidy daily dataframe.
    Kept separate from fetch() so it can be tested without network access."""
    params = response_json["properties"]["parameter"]
    dates = list(params["PRECTOTCORR"].keys())

    rows = []
    for d in dates:
        rows.append({
            "district": district,
            "date": pd.to_datetime(d, format="%Y%m%d"),
            "rainfall_mm": params["PRECTOTCORR"][d],
            "temp_c": params["T2M"][d],
            "humidity_pct": params["RH2M"][d],
        })
    df = pd.DataFrame(rows)
    # NASA POWER uses -999 as a missing-value sentinel, this cleans it
    df = df.replace(-999, pd.NA)
    return df


def to_monthly(daily_df):
    daily_df["year"] = daily_df.date.dt.year
    daily_df["month"] = daily_df.date.dt.month
    monthly = daily_df.groupby(["district", "year", "month"]).agg(
        rainfall_mm=("rainfall_mm", "sum"),      # sum daily -> monthly total
        temp_c=("temp_c", "mean"),
        humidity_pct=("humidity_pct", "mean"),
    ).reset_index()
    return monthly


def pull_all_districts(start, end):
    """Makes live calls for all 10 districts."""
    all_daily = []
    for name, (lat, lon) in LESOTHO_DISTRICTS.items():
        raw = fetch_power_district(lat, lon, start, end)
        all_daily.append(parse_power_response(name, raw))
    daily_df = pd.concat(all_daily, ignore_index=True)
    return to_monthly(daily_df)


if __name__ == "__main__":
    # Offline test of the parsing logic using NASA POWER's real response schema
    fake_response = {
        "properties": {
            "parameter": {
                "PRECTOTCORR": {"20260101": 2.1, "20260102": 0.0, "20260103": 5.4},
                "T2M": {"20260101": 22.3, "20260102": 23.1, "20260103": 21.8},
                "RH2M": {"20260101": 55.0, "20260102": -999, "20260103": 60.2},
            }
        }
    }
    daily = parse_power_response("Mafeteng", fake_response)
    print("Parsed daily data:")
    print(daily)
    print("\nMissing-value handling check (row 2 humidity should be <NA>):")
    print(daily.loc[1, "humidity_pct"])

    monthly = to_monthly(daily)
    print("\nAggregated to monthly:")
    print(monthly)
