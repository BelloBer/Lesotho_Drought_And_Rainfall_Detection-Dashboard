"""
Fetches Lesotho's 10 district (ADM1) boundary polygons from geoBoundaries.
Run this locally needs live internet access.

geoBoundaries is a free, open, versioned source of administrative
boundaries (https://www.geoboundaries.org). No API key required.
"""
import requests
import json

def fetch_lesotho_districts(out_path="lesotho_districts.geojson"):
    api_url = "https://www.geoboundaries.org/api/current/gbOpen/LSO/ADM1/"
    meta = requests.get(api_url, timeout=30).json()

    # "simplifiedGeometryGeoJSON" is a smaller file, good for aggregation work
    geojson_url = meta["simplifiedGeometryGeoJSON"]
    geojson_data = requests.get(geojson_url, timeout=30).json()

    with open(out_path, "w") as f:
        json.dump(geojson_data, f)

    print(f"Saved {len(geojson_data['features'])} district polygons to {out_path}")
    return geojson_data


if __name__ == "__main__":
    fetch_lesotho_districts()
