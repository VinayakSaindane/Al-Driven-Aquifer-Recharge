"""Reproducible GIS feature construction and XGBoost experiments.

The pipeline deliberately does not invent climate observations. Add
``data/rainfall.csv`` with columns ``district,year,annual_rainfall_mm,is_el_nino``
to enable the climate experiments and scenario endpoints.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import geopandas as gpd
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import LeaveOneGroupOut, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from xgboost import XGBClassifier

from .config import KONKAN_DISTRICTS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = ROOT / "outputs" / "backend"
PROJECTED_CRS = "EPSG:32643"
WEB_CRS = "EPSG:4326"
DISTRICTS = list(KONKAN_DISTRICTS)
TARGET = "recharge_class"
GIS_FEATURES = [
    "slope_zone", "soil", "lithology", "geomorphology", "lulc",
    "lineament_density", "drainage_density", "distance_to_lineament_m",
    "distance_to_drainage_m"
]


def _load(name: str) -> gpd.GeoDataFrame:
    path = DATA / name
    if not path.exists():
        return gpd.GeoDataFrame(columns=["geometry"], geometry="geometry", crs=WEB_CRS)
    return gpd.read_file(path)


def _repair(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    result = gdf.copy()
    result = result[result.geometry.notna() & ~result.geometry.is_empty].copy()
    result["geometry"] = result.geometry.make_valid()
    return result[result.geometry.notna() & ~result.geometry.is_empty].copy()


def _district_column(gdf: gpd.GeoDataFrame) -> str | None:
    return next((name for name in ("DTENAME", "dtename") if name in gdf.columns), None)


def _subset(gdf: gpd.GeoDataFrame, district: str) -> gpd.GeoDataFrame:
    column = _district_column(gdf)
    if column is None:
        return gdf.copy()
    return gdf[gdf[column].astype(str).str.strip().str.casefold() == district.casefold()].copy()


def _grid(boundary: gpd.GeoDataFrame, size_m: int = 1000) -> gpd.GeoDataFrame:
    min_x, min_y, max_x, max_y = boundary.total_bounds
    xs = np.arange(np.floor(min_x / size_m) * size_m, np.ceil(max_x / size_m) * size_m + size_m, size_m)
    ys = np.arange(np.floor(min_y / size_m) * size_m, np.ceil(max_y / size_m) * size_m + size_m, size_m)
    cells = [gpd.points_from_xy([x], [y])[0].buffer(size_m / 2, cap_style=3) for x in xs[:-1] for y in ys[:-1]]
    grid = gpd.GeoDataFrame(geometry=cells, crs=boundary.crs)
    grid = gpd.overlay(grid, boundary[["geometry"]], how="intersection")
    grid = grid[grid.geometry.area > 0].copy().reset_index(drop=True)
    grid["cell_id"] = np.arange(len(grid))
    return grid


def _dominant(grid: gpd.GeoDataFrame, layer: gpd.GeoDataFrame, field: str, output: str) -> gpd.GeoDataFrame:
    if layer.empty or field not in layer.columns:
        grid[output] = np.nan
        return grid
    source = _repair(layer[[field, "geometry"]])
    joined = gpd.sjoin(grid[["cell_id", "geometry"]], source, predicate="intersects", how="inner")
    if joined.empty:
        grid[output] = np.nan
        return grid
    areas = []
    for row in joined.itertuples():
        intersection_area = grid.loc[grid.cell_id == row.cell_id, "geometry"].iloc[0].intersection(source.loc[row.index_right, "geometry"]).area
        areas.append((row.cell_id, getattr(row, field), intersection_area))
    selected = pd.DataFrame(areas, columns=["cell_id", "value", "area"]).sort_values("area").drop_duplicates("cell_id", keep="last")
    return grid.merge(selected[["cell_id", "value"]], on="cell_id", how="left").rename(columns={"value": output})


def _line_density(grid: gpd.GeoDataFrame, layer: gpd.GeoDataFrame, output: str) -> gpd.GeoDataFrame:
    values = np.zeros(len(grid), dtype=float)
    if not layer.empty:
        source = _repair(layer[["geometry"]])
        for index, cell in enumerate(grid.geometry):
            values[index] = sum(cell.intersection(geometry).length for geometry in source.geometry) / 1000.0
    grid[output] = values / grid.geometry.area.to_numpy() * 1_000_000
    return grid


def _distance_to(grid: gpd.GeoDataFrame, layer: gpd.GeoDataFrame, output: str) -> gpd.GeoDataFrame:
    if layer.empty:
        grid[output] = np.nan
        return grid
    source = _repair(layer[["geometry"]])
    union = source.geometry.union_all()
    grid[output] = grid.geometry.centroid.distance(union)
    return grid


def _slope(value: object) -> float:
    numbers = [float(item) for item in re.findall(r"\d+(?:\.\d+)?", str(value))]
    return float(np.mean(numbers[:2])) if numbers else np.nan


def build_spatial_dataset() -> tuple[gpd.GeoDataFrame, dict]:
    admin = _repair(_load("admin_boundary.geojson")).to_crs(PROJECTED_CRS)
    admin = admin[admin["DTENAME"].astype(str).str.casefold().isin({item.casefold() for item in DISTRICTS})]
    boundaries = admin[["DTENAME", "geometry"]].dissolve("DTENAME", as_index=False)
    layer_names = {
        "priority": ("recharge_priority.geojson", "Recharge_priority", "recharge_class"),
        "slope": ("slope.geojson", "SLP_ZONE", "slope_zone"),
        "soil": ("soil.geojson", "TEXTURE", "soil"),
        "lithology": ("lithology.geojson", "Rock_Type", "lithology"),
        "geomorphology": ("geomorphology.geojson", "GEOM_L2_", "geomorphology"),
        "lulc": ("lulc.geojson", "LU_15_16_L2", "lulc"),
        "groundwater": ("groundwater_prospect.geojson", "GWP_Zones", "groundwater_prospect")
    }
    layers = {key: _repair(_load(filename)).to_crs(PROJECTED_CRS) for key, (filename, _, _) in layer_names.items()}
    lineaments = _repair(_load("lineaments.geojson")).to_crs(PROJECTED_CRS)
    drainage = _repair(_load("drainage_soi.geojson")).to_crs(PROJECTED_CRS)
    frames = []
    quality = {"invalid_repaired": 0, "source_layers": len(layers) + 2, "projected_crs": PROJECTED_CRS}
    for district in DISTRICTS:
        boundary = boundaries[boundaries.DTENAME.astype(str).str.casefold() == district.casefold()]
        if boundary.empty:
            continue
        grid = _grid(boundary)
        grid["district"] = district
        for key, (_, field, output) in layer_names.items():
            source = _subset(layers[key], district)
            if key == "soil":
                source = gpd.clip(source, boundary)
            grid = _dominant(grid, source, field, output)
        grid["slope_numeric"] = grid["slope_zone"].map(_slope)
        grid = _line_density(grid, _subset(lineaments, district), "lineament_density")
        grid = _line_density(grid, _subset(drainage, district), "drainage_density")
        grid = _distance_to(grid, _subset(lineaments, district), "distance_to_lineament_m")
        grid = _distance_to(grid, _subset(drainage, district), "distance_to_drainage_m")
        grid["cell_area_km2"] = grid.geometry.area / 1_000_000
        frames.append(grid)
    result = gpd.GeoDataFrame(pd.concat(frames, ignore_index=True), crs=PROJECTED_CRS)
    result["global_cell_id"] = np.arange(len(result))
    result[TARGET] = result[TARGET].astype("string")
    climate = DATA / "rainfall.csv"
    if climate.exists():
        rainfall = pd.read_csv(climate)
        required = {"district", "year", "annual_rainfall_mm", "is_el_nino"}
        missing = required - set(rainfall.columns)
        if missing:
            raise ValueError(f"rainfall.csv is missing columns: {sorted(missing)}")
        latest = rainfall.sort_values("year").drop_duplicates("district", keep="last")
        result = result.merge(latest[["district", "annual_rainfall_mm", "is_el_nino"]], on="district", how="left")
        quality["climate_source"] = str(climate.relative_to(ROOT))
    else:
        quality["climate_source"] = None
        quality["climate_note"] = "No rainfall.csv supplied; climate features and scenarios are unavailable."
    return result, quality


def _preprocessor(features: list[str], frame: pd.DataFrame) -> ColumnTransformer:
    numeric = [item for item in features if pd.api.types.is_numeric_dtype(frame[item])]
    categorical = [item for item in features if item not in numeric]
    return ColumnTransformer([
        ("numeric", Pipeline([( "imputer", SimpleImputer(strategy="median"))]), numeric),
        ("categorical", Pipeline([( "imputer", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), categorical)
    ])


def _fit_experiment(frame: gpd.GeoDataFrame, name: str, features: list[str]) -> dict:
    labeled = frame[frame[TARGET].notna() & (frame[TARGET].astype(str).str.len() > 0)].copy()
    labels = LabelEncoder().fit(labeled[TARGET].astype(str))
    y = labels.transform(labeled[TARGET].astype(str))
    X = labeled[features].copy()
    groups = labeled["district"].to_numpy()
    train, test = train_test_split(np.arange(len(labeled)), test_size=0.2, random_state=42, stratify=y if pd.Series(y).value_counts().min() > 1 else None)
    pre = _preprocessor(features, X)
    model = XGBClassifier(n_estimators=180, max_depth=5, learning_rate=0.05, subsample=0.85, colsample_bytree=0.85, objective="multi:softprob", eval_metric="mlogloss", random_state=42, tree_method="hist")
    pipe = Pipeline([( "preprocess", pre), ("model", model)])
    pipe.fit(X.iloc[train], y[train])
    predicted = pipe.predict(X.iloc[test])
    metrics = {
        "accuracy": float(accuracy_score(y[test], predicted)),
        "precision_weighted": float(precision_score(y[test], predicted, average="weighted", zero_division=0)),
        "recall_weighted": float(recall_score(y[test], predicted, average="weighted", zero_division=0)),
        "f1_weighted": float(f1_score(y[test], predicted, average="weighted", zero_division=0))
    }
    spatial = []
    logo = LeaveOneGroupOut()
    for train_index, test_index in logo.split(X, y, groups):
        if len(np.unique(y[train_index])) < 2:
            continue
        fold_classes = np.unique(y[train_index])
        fold_mapping = {label: index for index, label in enumerate(fold_classes)}
        fold_y_train = np.array([fold_mapping[label] for label in y[train_index]])
        fold_objective = "binary:logistic" if len(fold_classes) == 2 else "multi:softprob"
        fold_parameters = {"n_estimators": 120, "max_depth": 4, "learning_rate": 0.07, "objective": fold_objective, "eval_metric": "logloss" if len(fold_classes) == 2 else "mlogloss", "random_state": 42, "tree_method": "hist"}
        if len(fold_classes) > 2:
            fold_parameters["num_class"] = len(fold_classes)
        fold_pipe = Pipeline([("preprocess", _preprocessor(features, X)), ("model", XGBClassifier(**fold_parameters))])
        fold_pipe.fit(X.iloc[train_index], fold_y_train)
        fold_predicted = fold_pipe.predict(X.iloc[test_index])
        fold_predicted = np.array([fold_classes[int(label)] for label in fold_predicted])
        spatial.append(float(f1_score(y[test_index], fold_predicted, labels=fold_classes, average="weighted", zero_division=0)))
    transformed = pipe.named_steps["preprocess"].transform(X)
    explainer = __import__("shap").TreeExplainer(pipe.named_steps["model"])
    model_dir = OUTPUT / name
    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump({"pipeline": pipe, "labels": labels, "features": features, "explainer": explainer}, model_dir / "model.joblib")
    return {"experiment_id": name, "features": features, "samples": int(len(labeled)), "train_size": int(len(train)), "validation_size": int(len(test)), "metrics": metrics, "spatial_validation_f1": spatial, "classes": labels.classes_.tolist(), "model": "XGBClassifier"}


def run_pipeline() -> dict:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    frame, quality = build_spatial_dataset()
    experiments = [_fit_experiment(frame, "gis_only", GIS_FEATURES)]
    artifact = joblib.load(OUTPUT / "gis_only" / "model.joblib")
    frame["predicted_recharge_class"] = artifact["labels"].inverse_transform(artifact["pipeline"].predict(frame[GIS_FEATURES]))
    frame["prediction_confidence"] = artifact["pipeline"].predict_proba(frame[GIS_FEATURES]).max(axis=1)
    frame.to_crs(WEB_CRS).to_file(OUTPUT / "spatial_dataset.geojson", driver="GeoJSON")
    frame.drop(columns="geometry").to_csv(OUTPUT / "spatial_dataset.csv", index=False)
    climate_features = ["annual_rainfall_mm", "is_el_nino"]
    if all(item in frame.columns and frame[item].notna().any() for item in climate_features):
        experiments.append(_fit_experiment(frame, "gis_rainfall", GIS_FEATURES + ["annual_rainfall_mm"]))
        experiments.append(_fit_experiment(frame, "gis_rainfall_elnino", GIS_FEATURES + climate_features))
    manifest = {"generated_at": datetime.now(timezone.utc).isoformat(), "quality": quality, "experiments": experiments}
    (OUTPUT / "experiments.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the AquaMap spatial dataset and experiments")
    parser.parse_args()
    print(json.dumps(run_pipeline(), indent=2))