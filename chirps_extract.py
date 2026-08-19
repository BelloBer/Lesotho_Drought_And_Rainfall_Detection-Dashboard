"""
Pull CHIRPS rainfall data for Lesotho's districts via Google Earth Engine.
Run this locally — requires the one-time Earth Engine setup
(see the setup guide: sign up, pip install earthengine-api, ee.Authenticate()).
"""
import ee

def init_earth_engine(project_id):
    ee.Initialize(project=project_id)


def load_districts_from_geojson(path="lesotho_districts.geojson"):
    """Loads district polygons as an ee.FeatureCollection directly from a
    local file, avoiding a manual asset upload step. Built directly on the
    core ee library rather than geemap, since geemap's geojson_to_ee helper
    has moved/changed across versions."""
    import json
    with open(path) as f:
        geojson = json.load(f)

    features = []
    for feat in geojson["features"]:
        geom = ee.Geometry(feat["geometry"])
        props = feat.get("properties", {})
        features.append(ee.Feature(geom, props))

    return ee.FeatureCollection(features)


def pull_chirps_monthly(districts_fc, start_date, end_date):
    """Returns an ee.FeatureCollection with monthly rainfall per district."""
    chirps = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY") \
        .filterDate(start_date, end_date) \
        .select("precipitation")

    def reduce_image(img):
        stats = img.reduceRegions(
            collection=districts_fc,
            reducer=ee.Reducer.mean(),
            scale=5000,
        )
        date_str = img.date().format("YYYY-MM-dd")
        return stats.map(lambda f: f.set("date", date_str))

    daily_results = chirps.map(reduce_image).flatten()
    return daily_results


def export_to_drive(feature_collection, description="chirps_lesotho_export"):
    task = ee.batch.Export.table.toDrive(
        collection=feature_collection,
        description=description,
        fileFormat="CSV",
    )
    task.start()
    print(f"Export task '{description}' started — check Earth Engine Tasks tab or Google Drive.")
    return task


if __name__ == "__main__":
    PROJECT_ID = "drought-detection-dashboard"  # Earth Engine project ID
    init_earth_engine(PROJECT_ID)

    districts = load_districts_from_geojson("lesotho_districts.geojson")
    results = pull_chirps_monthly(districts, "1991-01-01", "2026-08-01")
    export_to_drive(results, description="chirps_lesotho_1991_2026")
    