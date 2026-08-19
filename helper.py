# import pandas as pd
# df = pd.read_csv("lesotho_full_context.csv")
# current = df[df.year.isin([2025, 2026])]
# print(current.spi_lite.mean())
# print(current.spi_lite.describe())

import pandas as pd
df = pd.read_csv("lesotho_full_context.csv")
current = df[df.year.isin([2025, 2026])]

outlier = current[current.spi_lite > 5]
print(outlier[["district","year","month","rainfall_mm","clim_mean","clim_std","pct_of_normal","spi_lite"]])