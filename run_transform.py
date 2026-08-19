"""
Run this after downloading the CHIRPS export from Google Drive.
Converts the raw Earth Engine export into the tidy monthly format
anomalies.py expects.
"""
from chirps_to_monthly import clean_chirps_export

INPUT_FILE = "chirps_lesotho_1991_2026.csv"   # raw Earth Engine export
OUTPUT_FILE = "chirps_monthly.csv"             # feeds into anomalies.py

monthly = clean_chirps_export(INPUT_FILE)
monthly.to_csv(OUTPUT_FILE, index=False)

print(f"Wrote {len(monthly)} district-month rows to {OUTPUT_FILE}")
print(monthly.head())