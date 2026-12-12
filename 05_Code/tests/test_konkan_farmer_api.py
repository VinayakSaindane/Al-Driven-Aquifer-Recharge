"""Automated test suite for Konkan Krishi AI live endpoints and dynamic engines."""

import pytest
from fastapi.testclient import TestClient
from backend.api import app

client = TestClient(app)


def test_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert "Konkan" in data["scope"]


def test_cors_preflight_options():
    """Verify that OPTIONS preflight requests succeed for IPv6 [::]:8080, localhost:8080, and 127.0.0.1:8080."""
    origins = ["http://[::]:8080", "http://localhost:8080", "http://127.0.0.1:8080"]
    for orig in origins:
        res = client.options("/api/farmer/diagnose", headers={
            "Origin": orig,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type"
        })
        assert res.status_code == 200
        allowed = res.headers.get("access-control-allow-origin")
        assert allowed == "*" or allowed == orig


def test_serve_home_index():
    """Verify GET / directly serves the interactive HTML dashboard."""
    res = client.get("/")
    assert res.status_code == 200
    assert "Konkan Krishi AI" in res.text


def test_talukas_endpoint():
    res = client.get("/api/konkan/talukas")
    assert res.status_code == 200
    data = res.json()
    assert "districts" in data
    assert len(data["districts"]) == 5  # Palghar, Thane, Raigad, Ratnagiri, Sindhudurg


def test_live_enso_endpoint():
    res = client.get("/api/live/enso")
    assert res.status_code == 200
    data = res.json()
    assert "oni_anomaly" in data
    assert "category" in data
    assert "impact_konkan" in data


def test_live_weather_endpoint():
    # Ratnagiri coordinates
    res = client.get("/api/live/weather?lat=16.99&lon=73.30")
    assert res.status_code == 200
    data = res.json()
    assert "current" in data
    assert "soil_moisture" in data
    assert "forecast_7day" in data


def test_live_mandi_endpoint():
    res = client.get("/api/live/mandi")
    assert res.status_code == 200
    data = res.json()
    assert "commodities" in data
    assert "alphonso_mango" in data["commodities"]
    assert "paddy_karjat" in data["commodities"]
    assert "finger_millet_nachani" in data["commodities"]


def test_diagnose_endpoint():
    payload = {
        "latitude": 16.99,
        "longitude": 73.30,
        "taluka": "Ratnagiri",
        "district": "Ratnagiri",
        "acres": 2.0,
        "gunthas": 20.0,
        "water_source": "open_well",
        "season": "kharif",
        "farming_goal": "max_profit"
    }
    res = client.post("/api/farmer/diagnose", json=payload, headers={"Origin": "http://[::]:8080"})
    assert res.status_code == 200
    data = res.json()

    assert data["input_profile"]["total_acres"] == 2.5
    assert data["spatial_diagnostic"]["district"] == "Ratnagiri"
    assert "Deep Red Laterite" in data["spatial_diagnostic"]["soil"]["name_en"]
    assert data["spatial_diagnostic"]["gis_recommended_structure"]
    assert data["ml_prediction"]["status"] == "success"
    assert data["ml_prediction"]["predicted_class"] in ["High", "Moderate", "Low"]
    assert data["ml_prediction"]["confidence_pct"] > 0
    assert data["water_and_recharge"]["hydrology"]["total_harvestable_runoff_m3"] > 0
    assert len(data["crop_intelligence"]["recommendations"]["kharif_monsoon"]) > 0
    assert len(data["financial_economics"]["crops_evaluated"]) > 0
    assert len(data["government_subsidies"]["eligible_schemes"]) >= 2


def test_diagnose_climate_scenario_override():
    base = {
        "latitude": 16.99,
        "longitude": 73.30,
        "taluka": "Ratnagiri",
        "district": "Ratnagiri",
        "acres": 2.0,
        "gunthas": 0.0,
        "water_source": "rainfed",
        "season": "kharif",
    }
    res_norm = client.post("/api/farmer/diagnose", json={**base, "climate_scenario": "normal"}).json()
    res_sev = client.post("/api/farmer/diagnose", json={**base, "climate_scenario": "severe"}).json()
    assert res_norm["water_and_recharge"]["hydrology"]["total_harvestable_runoff_m3"] > res_sev["water_and_recharge"]["hydrology"]["total_harvestable_runoff_m3"]


def test_export_dossier_bilingual():
    diag = client.post("/api/farmer/diagnose", json={
        "latitude": 16.99, "longitude": 73.30, "acres": 1.5, "gunthas": 0.0, "water_source": "open_well"
    }).json()
    for lang in ("en", "mr"):
        res = client.post("/api/farmer/export-dossier", json={"diagnose_payload": diag, "language": lang})
        assert res.status_code == 200
        assert "<!DOCTYPE html>" in res.text


def test_scenario_simulate():
    payload = {
        "acres": 2.0,
        "gunthas": 0.0,
        "soil_code": "laterite_jambha",
        "water_source": "rainfed",
        "normal_rainfall_mm": 3000.0,
        "el_nino_stress_pct": 30.0
    }
    res = client.post("/api/farmer/scenario-simulate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["simulated_deficit_pct"] == 30.0
    assert data["harvestable_runoff_m3"] > 0
