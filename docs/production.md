# Production Shape

## What Users Get

| Persona | Useful workflow | Evidence shown |
| --- | --- | --- |
| Farmer / FPO | Find a cell, compare reference and dry rainfall, inspect suitable structure | soil, drainage, distance to drainage, prediction confidence, limitations |
| Developer / industry | Screen a site before a hydrogeological consultant visit | spatial prediction, lineament proximity, recommendation reasons, provenance |
| Government planner / NGO | Filter a district and prioritize interventions | map layer, district comparison, structure suitability, model and validation metrics |
| Faculty / researcher | Audit the method and reproduce a run | dataset quality, experiment metrics, spatial validation, SHAP factors, source metadata |

## Live Data Sources

The current climate ingest uses:

- NASA POWER monthly `PRECTOTCORR` at district centroids, aggregated to annual millimetres. The service supports point and regional JSON/CSV requests and provides meteorological data from MERRA-2 from 1981 onward.
- NOAA CPC Oceanic Nino Index, using the JJA anomaly and a documented `>= 0.5 C` indicator.

The repository stores the resulting `data/rainfall.csv` and `data/climate_provenance.json`. For a higher-resolution production release, replace centroid sampling with CHIRPS global rainfall rasters or ERA5 0.25-degree monthly precipitation zonal statistics.

## Deployment Boundary

```text
Browser / MapLibre or Leaflet
        |
        v
FastAPI service
        |
        +-- cached spatial artifacts and model registry
        +-- object storage for GeoParquet/GeoJSON/model files
        +-- PostgreSQL/PostGIS for filtered spatial queries at scale
        +-- scheduled climate ingestion and model rebuild jobs
```

Run locally:

```bash
python -m backend.ingest_climate
python -m backend.pipeline
AQUAMAP_CORS_ORIGINS=http://127.0.0.1:8080 python -m uvicorn backend.api:app --host 0.0.0.0 --port 8000
cd multi_district_recharge_website/website && python -m http.server 8080
```

For production, put the API behind TLS and an identity-aware proxy, set an explicit `AQUAMAP_CORS_ORIGINS`, move artifacts to object storage, use PostGIS for spatial filtering, and run ingestion/model jobs outside request workers. Do not expose the wildcard CORS policy or allow arbitrary model rebuilds from the public browser.

## Method Limits

- The supplied recharge class is a spatial label, not a time series of observed recharge. Climate ablation results therefore measure model sensitivity to the available label, not causal climate impact.
- Centroid rainfall is appropriate for a reproducible first release, not site-scale hydrology.
- Recommendations are screening outputs and require field infiltration, flood-flow, water-quality, and engineering checks.