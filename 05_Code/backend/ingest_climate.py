"""Download reproducible climate inputs from official public services.

Sources:
* NASA POWER monthly PRECTOTCORR, point API, 1981-present.
* NOAA CPC Oceanic Nino Index (ONI), 1950-present.

The output matches the pipeline contract: district, year, annual_rainfall_mm,
and is_el_nino. Values are downloaded at district centroids and should be
replaced by gridded CHIRPS or ERA5 zonal statistics for higher-resolution use.
"""

from __future__ import annotations

import argparse
import calendar
import io
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import pandas as pd

from .pipeline import DATA, DISTRICTS, PROJECTED_CRS, ROOT, _repair

NASA_URL = "https://power.larc.nasa.gov/api/temporal/monthly/point"
NOAA_ONI_URL = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"
START_YEAR = 1981
END_YEAR = datetime.now(timezone.utc).year - 1


def _fetch_json(url: str, params: dict) -> dict:
    query = urllib.parse.urlencode(params)
    with urllib.request.urlopen(f"{url}?{query}", timeout=60) as response:
        return json.load(response)


def _district_centroids() -> dict[str, tuple[float, float]]:
    admin = _repair(gpd.read_file(DATA / "admin_boundary.geojson")).to_crs(PROJECTED_CRS)
    boundaries = admin[admin["DTENAME"].astype(str).str.casefold().isin({item.casefold() for item in DISTRICTS})].dissolve("DTENAME")
    centroids = boundaries.geometry.centroid.to_crs("EPSG:4326")
    return {name: (float(point.y), float(point.x)) for name, point in centroids.items()}


def download_rainfall() -> pd.DataFrame:
    records = []
    for district, (latitude, longitude) in _district_centroids().items():
        payload = _fetch_json(NASA_URL, {
            "parameters": "PRECTOTCORR",
            "community": "AG",
            "longitude": longitude,
            "latitude": latitude,
            "start": START_YEAR,
            "end": END_YEAR,
            "format": "JSON"
        })
        values = payload["properties"]["parameter"]["PRECTOTCORR"]
        for key, value in values.items():
            year, month = int(key[:4]), int(key[4:])
            if month > 12 or value is None or value < -900:
                continue
            records.append({"district": district, "year": year, "month": month, "rainfall_mm": float(value) * calendar.monthrange(year, month)[1]})
    monthly = pd.DataFrame(records)
    return monthly.groupby(["district", "year"], as_index=False)["rainfall_mm"].sum().rename(columns={"rainfall_mm": "annual_rainfall_mm"})


def download_oni() -> pd.DataFrame:
    with urllib.request.urlopen(NOAA_ONI_URL, timeout=60) as response:
        text = response.read().decode("utf-8")
    rows = []
    for line in io.StringIO(text):
        fields = line.split()
        if len(fields) != 4 or fields[0] not in {"JJA", "JAS", "ASO"}:
            continue
        try:
            rows.append({"year": int(fields[1]), "season": fields[0], "oni_anomaly": float(fields[3])})
        except ValueError:
            continue
    oni = pd.DataFrame(rows)
    # JJA is the first complete monsoon-season signal; fall back to the
    # seasonal maximum if a year is missing that record.
    jja = oni[oni["season"] == "JJA"].set_index("year")["oni_anomaly"]
    maximum = oni.groupby("year")["oni_anomaly"].max()
    annual = pd.DataFrame({"year": sorted(oni.year.unique())})
    annual["oni_anomaly"] = annual["year"].map(jja).fillna(annual["year"].map(maximum))
    annual["is_el_nino"] = (annual["oni_anomaly"] >= 0.5).astype(int)
    return annual


def main() -> None:
    parser = argparse.ArgumentParser(description="Download NASA POWER rainfall and NOAA ONI inputs")
    parser.parse_args()
    rainfall = download_rainfall()
    oni = download_oni()
    output = rainfall.merge(oni[["year", "oni_anomaly", "is_el_nino"]], on="year", how="left")
    output_path = DATA / "rainfall.csv"
    output.to_csv(output_path, index=False)
    provenance = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "output": str(output_path.relative_to(ROOT)),
        "rainfall_source": NASA_URL,
        "rainfall_variable": "PRECTOTCORR",
        "rainfall_method": "district centroid monthly values summed to annual millimetres",
        "enso_source": NOAA_ONI_URL,
        "enso_method": "JJA ONI anomaly >= 0.5 C, falling back to seasonal maximum",
        "start_year": START_YEAR,
        "end_year": END_YEAR,
        "limitations": ["centroid sampling is not a gridded rainfall surface", "ONI is a Pacific teleconnection indicator, not local rainfall causation"]
    }
    (DATA / "climate_provenance.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    print(f"Wrote {output_path} with {len(output)} district-year records")


if __name__ == "__main__":
    main()