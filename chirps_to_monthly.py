"""
Transforms a raw Earth Engine CHIRPS export (daily, per-district) into the
tidy district/year/month/rainfall_mm format spi_calculator.py expects.
"""
import pandas as pd

def clean_chirps_export(path):
    df = pd.read_csv(path)

    # shapeName comes back as "Mokhotlong District" etc, strip the suffix
    df["district"] = df["shapeName"].str.replace(" District", "", regex=False)

    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

    # 'mean' is daily rainfall in mm/day per district , sum across the month
    monthly = df.groupby(["district", "year", "month"]).agg(
        rainfall_mm=("mean", "sum")
    ).reset_index()

    return monthly


if __name__ == "__main__":
    # Offline test using synthetic data shaped exactly like the real export
    import io
    sample_csv = """system:index,date,mean,shapeGroup,shapeID,shapeISO,shapeName,shapeType,.geo
20200101_0,2020-01-01,0.5,LSO,1,LSO-ML,Mokhotlong District,ADM1,{}
20200102_0,2020-01-02,1.2,LSO,1,LSO-ML,Mokhotlong District,ADM1,{}
20200103_0,2020-01-03,0.0,LSO,1,LSO-ML,Mokhotlong District,ADM1,{}
20200101_1,2020-01-01,0.0,LSO,2,LSO-MS,Maseru District,ADM1,{}
20200102_1,2020-01-02,2.1,LSO,2,LSO-MS,Maseru District,ADM1,{}
"""
    df = pd.read_csv(io.StringIO(sample_csv))
    df["district"] = df["shapeName"].str.replace(" District", "", regex=False)
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    monthly = df.groupby(["district", "year", "month"]).agg(rainfall_mm=("mean", "sum")).reset_index()
    print("Transformed monthly totals:")
    print(monthly)
