from nasa_power_extract import pull_all_districts

monthly_power = pull_all_districts(start="20200101", end="20260801")
monthly_power.to_csv("nasa_power_monthly.csv", index=False)