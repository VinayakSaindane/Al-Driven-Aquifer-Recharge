"""Live XGBoost + SHAP Aquifer Recharge ML Inference Engine.
Loads the trained XGBoost classifier (gis_rainfall_elnino / gis_only) and runs
real-time recharge potential classification & SHAP explainability for any Konkan coordinate.
"""

from __future__ import annotations
from functools import lru_cache
from typing import Any, Dict, List, Optional

import geopandas as gpd
import joblib
import numpy as np
import pandas as pd
from pyproj import Transformer
from shapely.geometry import Point

from .config import DATA_DIR, KONKAN_DISTRICTS, OUTPUT_DIR, PROJECTED_CRS, WEB_CRS


@lru_cache(maxsize=2)
def _load_model_artifact(name: str = "gis_rainfall_elnino") -> Optional[Dict[str, Any]]:
    path = OUTPUT_DIR / name / "model.joblib"
    if not path.exists():
        path = OUTPUT_DIR / "gis_only" / "model.joblib"
    if not path.exists():
        return None
    return joblib.load(path)


@lru_cache(maxsize=1)
def _load_spatial_cells() -> gpd.GeoDataFrame:
    path = OUTPUT_DIR / "spatial_dataset.geojson"
    if not path.exists():
        return gpd.GeoDataFrame()
    gdf = gpd.read_file(path)
    if "district" in gdf.columns:
        gdf = gdf[gdf["district"].isin(KONKAN_DISTRICTS)].copy()
    if gdf.crs != WEB_CRS:
        gdf = gdf.to_crs(WEB_CRS)
    return gdf


@lru_cache(maxsize=1)
def _load_projected_lineaments() -> Optional[gpd.GeoDataFrame]:
    path = DATA_DIR / "lineaments.geojson"
    if not path.exists():
        return None
    gdf = gpd.read_file(path)
    return gdf.to_crs(PROJECTED_CRS)


@lru_cache(maxsize=1)
def _load_projected_drainage() -> Optional[gpd.GeoDataFrame]:
    path = DATA_DIR / "drainage_soi.geojson"
    if not path.exists():
        return None
    gdf = gpd.read_file(path)
    return gdf.to_crs(PROJECTED_CRS)


_TO_UTM = Transformer.from_crs(WEB_CRS, PROJECTED_CRS, always_xy=True)


def _compute_live_hydro_distances(latitude: float, longitude: float) -> tuple[float, float, float, float]:
    """Compute real distance_to_lineament_m, distance_to_drainage_m, and local densities in EPSG:32643."""
    x, y = _TO_UTM.transform(longitude, latitude)
    pt = Point(x, y)
    buf = pt.buffer(1000.0)  # 1 km radius window

    lin_dist, lin_dens = 850.0, 0.25
    lin_gdf = _load_projected_lineaments()
    if lin_gdf is not None and not lin_gdf.empty:
        nearby = lin_gdf[lin_gdf.intersects(pt.buffer(10000.0))]
        if not nearby.empty:
            lin_dist = float(nearby.geometry.distance(pt).min())
            local_len_km = float(nearby.geometry.intersection(buf).length.sum() / 1000.0)
            lin_dens = round(local_len_km / (np.pi * 1.0), 4)

    drn_dist, drn_dens = 400.0, 1.4
    drn_gdf = _load_projected_drainage()
    if drn_gdf is not None and not drn_gdf.empty:
        nearby = drn_gdf[drn_gdf.intersects(pt.buffer(10000.0))]
        if not nearby.empty:
            drn_dist = float(nearby.geometry.distance(pt).min())
            local_len_km = float(nearby.geometry.intersection(buf).length.sum() / 1000.0)
            drn_dens = round(local_len_km / (np.pi * 1.0), 4)

    return round(lin_dist, 1), round(drn_dist, 1), lin_dens, drn_dens


def predict_recharge_potential(
    latitude: float,
    longitude: float,
    district: str,
    soil_code: str,
    annual_rainfall_mm: float,
    is_el_nino: int,
) -> Dict[str, Any]:
    """Run live XGBoost recharge classification and SHAP feature attribution."""
    artifact = _load_model_artifact("gis_rainfall_elnino")
    if artifact is None:
        return {
            "status": "unavailable",
            "model_id": None,
            "predicted_class": "Moderate",
            "confidence_pct": 0.0,
            "probabilities": {},
            "top_drivers": [],
            "feature_source": "fallback",
        }

    pipe = artifact["pipeline"]
    labels = artifact["labels"]
    features: List[str] = artifact["features"]

    # 1. Try exact/nearest grid cell from spatial_dataset.geojson (within ~5 km)
    cells = _load_spatial_cells()
    row_dict: Dict[str, Any] = {}
    feature_source = "live_gis_hydrology"

    if not cells.empty:
        pt = Point(longitude, latitude)
        hit = cells[cells.contains(pt)]
        if not hit.empty:
            cell = hit.iloc[0]
            feature_source = "spatial_grid_cell"
        else:
            dists = cells.geometry.centroid.distance(pt)
            min_idx = dists.idxmin()
            if float(dists.loc[min_idx]) <= 0.05:
                cell = cells.loc[min_idx]
                feature_source = "nearest_spatial_cell"
            else:
                cell = None
        if cell is not None:
            for col in features:
                if col in cell.index and pd.notna(cell[col]):
                    row_dict[col] = cell[col]

    # 2. Fill any missing GIS features from live vector layers & Konkan hydrogeology
    if len(row_dict) < len([f for f in features if f not in ("annual_rainfall_mm", "is_el_nino")]):
        lin_dist, drn_dist, lin_dens, drn_dens = _compute_live_hydro_distances(latitude, longitude)
        is_south = district in ("Ratnagiri", "Sindhudurg")
        defaults = {
            "slope_zone": "Moderate" if is_south else "Upper Recharge",
            "soil": "Sandy clay loam" if soil_code == "laterite_jambha" else ("Sandy" if soil_code == "coastal_retad_kharland" else "Silty clay"),
            "lithology": "Laterite / Deccan Basalt" if is_south else "Basaltic Lava Flows",
            "geomorphology": "Dissected Plateau" if is_south else "Structural Plateau",
            "lulc": "Plantation / Scrub" if is_south else "Agriculture",
            "lineament_density": lin_dens,
            "drainage_density": drn_dens,
            "distance_to_lineament_m": lin_dist,
            "distance_to_drainage_m": drn_dist,
        }
        for k, v in defaults.items():
            row_dict.setdefault(k, v)

    # 3. Override dynamic climate features with live scenario/API values
    row_dict["annual_rainfall_mm"] = float(annual_rainfall_mm)
    row_dict["is_el_nino"] = int(is_el_nino)

    X_df = pd.DataFrame([{f: row_dict.get(f, np.nan) for f in features}])
    probs = pipe.predict_proba(X_df)[0]
    pred_idx = int(np.argmax(probs))
    pred_class = str(labels.inverse_transform([pred_idx])[0])
    prob_map = {str(cls): round(float(p) * 100.0, 1) for cls, p in zip(labels.classes_, probs)}

    # 4. Compute top SHAP drivers for the predicted class
    top_drivers: List[Dict[str, Any]] = []
    explainer = artifact.get("explainer")
    if explainer is not None:
        try:
            pre = pipe.named_steps["preprocess"]
            X_trans = pre.transform(X_df)
            feat_names = list(pre.get_feature_names_out())
            shap_vals = explainer.shap_values(X_trans)
            if isinstance(shap_vals, list):
                cls_vals = np.asarray(shap_vals[pred_idx])[0]
            elif getattr(shap_vals, "ndim", 0) == 3:
                cls_vals = shap_vals[0, :, pred_idx]
            else:
                cls_vals = np.asarray(shap_vals)[0]

            ranked = sorted(
                zip(feat_names, cls_vals),
                key=lambda item: abs(float(item[1])),
                reverse=True,
            )[:4]
            for fname, val in ranked:
                clean_name = fname.replace("numeric__", "").replace("categorical__", "").replace("_", " ")
                top_drivers.append({
                    "feature": clean_name,
                    "impact": round(float(val), 4),
                    "direction": "increases" if float(val) >= 0 else "decreases",
                })
        except Exception:
            top_drivers = []

    return {
        "status": "success",
        "model_id": "gis_rainfall_elnino" if "is_el_nino" in features else "gis_only",
        "predicted_class": pred_class,
        "confidence_pct": round(float(probs[pred_idx]) * 100.0, 1),
        "probabilities_pct": prob_map,
        "top_drivers": top_drivers,
        "feature_source": feature_source,
        "hydro_metrics": {
            "distance_to_lineament_m": row_dict.get("distance_to_lineament_m"),
            "distance_to_drainage_m": row_dict.get("distance_to_drainage_m"),
            "lineament_density": row_dict.get("lineament_density"),
            "drainage_density": row_dict.get("drainage_density"),
        },
    }
