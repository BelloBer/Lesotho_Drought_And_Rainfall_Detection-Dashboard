import pandas as pd
from spi_calculator import compute_anomaly

df = pd.read_csv("chirps_monthly.csv")  

result = compute_anomaly(df, baseline_years=(1991, 2020))
result.to_csv("lesotho_rainfall_anomalies.csv", index=False)

# Filtering down to just the "current" period we're actually monitoring
current = result[result.year.isin([2025, 2026])]

# Display which districts are currently flagged
print(current[current.status != "normal"])