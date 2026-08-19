from merge_context import merge_anomalies_with_power

merged = merge_anomalies_with_power("lesotho_rainfall_anomalies.csv", "nasa_power_monthly.csv")
merged.to_csv("lesotho_full_context.csv", index=False)

# Quick look at flagged districts with their temp/humidity context
current = merged[merged.year.isin([2025, 2026])]
print(current[current.status != "normal"][["district","year","month","status","spi_lite","temp_c","humidity_pct"]])
#print(merged[merged.status != "normal"][["district","year","month","status","spi_lite","temp_c","humidity_pct"]])