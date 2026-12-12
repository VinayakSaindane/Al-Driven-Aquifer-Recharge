"""FastAPI Backend for Konkan Krishi AI (कोकण कृषी AI).
100% Dynamic Architecture Powered by Live APIs (NOAA CPC, Open-Meteo, APMC Mandi) & Geospatial Hydrology.
"""

from __future__ import annotations
import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

import geopandas as gpd
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .config import KONKAN_DISTRICTS, DISTRICT_DISPLAY, DISTRICT_ANNUAL_RAINFALL_MM, TALUKA_CENTROIDS, DATA_DIR, OUTPUT_DIR, ROOT
from .live_enso import fetch_live_oni
from .live_weather import fetch_live_weather
from .live_mandi import fetch_live_mandi_prices
from .soil_engine import diagnose_location, SOIL_PROFILES
from .water_engine import calculate_water_budget
from .crop_engine import recommend_crops
from .economics_engine import calculate_farm_financials
from .subsidy_engine import match_subsidies
from .ml_engine import predict_recharge_potential

app = FastAPI(
    title="Konkan Krishi AI - Climate & Water Intelligence Engine",
    description="End-to-end dynamic agricultural and hydraulic platform for Konkan farmers.",
    version="2.0.0"
)

# Robust CORS Configuration: Allow all origins so http://[::]:8080, localhost, 127.0.0.1 work seamlessly
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static website directly so user can access at http://127.0.0.1:8000/
website_dir = ROOT / "multi_district_recharge_website" / "website"
if website_dir.exists():
    app.mount("/website", StaticFiles(directory=str(website_dir), html=True), name="website")


@app.get("/", response_class=FileResponse)
@app.head("/")
def serve_home():
    """Serve the farmer web dashboard directly on the root endpoint."""
    index_path = ROOT / "multi_district_recharge_website" / "website" / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "Konkan Krishi AI API is running"}


@app.get("/konkan_gw_prospects.geojson", response_class=FileResponse)
def serve_gw_geojson():
    """Serve the groundwater prospects geojson from root URL."""
    geojson_path = ROOT / "multi_district_recharge_website" / "website" / "konkan_gw_prospects.geojson"
    if geojson_path.exists():
        return FileResponse(geojson_path, media_type="application/geo+json")
    return {"detail": "GeoJSON not found"}


# ---------------------------------------------------------
# Request Models
# ---------------------------------------------------------

class FarmerDiagnoseRequest(BaseModel):
    latitude: float = Field(..., ge=15.0, le=21.0, description="Latitude inside Konkan")
    longitude: float = Field(..., ge=72.0, le=75.0, description="Longitude inside Konkan")
    taluka: Optional[str] = Field(None, description="Taluka name")
    district: Optional[str] = Field(None, description="District name")
    acres: float = Field(1.0, ge=0.0, le=500.0, description="Land size in Acres")
    gunthas: float = Field(0.0, ge=0.0, le=39.9, description="Land size in Gunthas (1 Acre = 40 Gunthas)")
    soil_override: Optional[str] = Field(None, description="Optional soil type override")
    water_source: str = Field("rainfed", description="Water asset: rainfed, open_well, borewell, farm_pond, river_lift")
    season: str = Field("kharif", description="Season: kharif, rabi, summer, perennial")
    farming_goal: str = Field("max_profit", description="Goal: max_profit, water_security, orchard_investment")
    climate_scenario: Optional[str] = Field("live", description="Scenario override: live, normal, elnino, severe")


class ScenarioSimulateRequest(BaseModel):
    acres: float = Field(1.0, ge=0.1)
    gunthas: float = Field(0.0, ge=0.0)
    soil_code: str = Field("laterite_jambha")
    water_source: str = Field("rainfed")
    normal_rainfall_mm: float = Field(3000.0)
    el_nino_stress_pct: float = Field(25.0, ge=0.0, le=100.0, description="Custom simulated rainfall deficit percentage")


class ExportDossierRequest(BaseModel):
    diagnose_payload: Dict[str, Any]
    language: str = Field("en", description="'en' for English or 'mr' for Marathi")


# ---------------------------------------------------------
# Live API Endpoints
# ---------------------------------------------------------

@app.get("/api/health")
def health() -> dict:
    return {
        "status": "healthy",
        "service": "Konkan Krishi AI",
        "scope": "5 Konkan Coastal Districts (Palghar, Thane, Raigad, Ratnagiri, Sindhudurg)",
        "mode": "100% Dynamic Live API Engine"
    }


@app.get("/api/konkan/talukas")
def get_konkan_talukas() -> dict:
    """Return all 46 Konkan talukas grouped by district with geographic coordinates."""
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for district in KONKAN_DISTRICTS:
        grouped[district] = []

    for taluka_name, meta in sorted(TALUKA_CENTROIDS.items()):
        dist = meta["district"]
        if dist in grouped:
            grouped[dist].append({
                "taluka": taluka_name,
                "district": dist,
                "latitude": meta["lat"],
                "longitude": meta["lon"]
            })

    return {
        "status": "success",
        "districts": [
            {"id": d, "name": DISTRICT_DISPLAY.get(d, d), "talukas": grouped[d]}
            for d in KONKAN_DISTRICTS
        ]
    }


@app.get("/api/live/enso")
def get_live_enso() -> dict:
    """Live NOAA CPC Oceanic Niño Index (ONI) & ENSO climate stress classification."""
    return fetch_live_oni()


@app.get("/api/live/weather")
def get_live_weather(
    lat: float = Query(..., ge=15.0, le=21.0),
    lon: float = Query(..., ge=72.0, le=75.0)
) -> dict:
    """Live Open-Meteo agro weather, 7-day precipitation forecast, and root-zone soil moisture."""
    return fetch_live_weather(lat, lon)


@app.get("/api/live/mandi")
def get_live_mandi() -> dict:
    """Live Maharashtra APMC wholesale mandi rates & official MSP baselines."""
    return fetch_live_mandi_prices()


@app.post("/api/farmer/diagnose")
def diagnose_farmer_plan(req: FarmerDiagnoseRequest) -> dict:
    """Master Dynamic Diagnostic Pipeline.
    Runs live spatial query, live NOAA ONI, live Open-Meteo weather, live Mandi rates,
    dynamic Rational Method water sizing, crop advisory, financial profit, and subsidies.
    """
    # 1. Live Spatial & Soil Diagnostic
    spatial_result = diagnose_location(
        latitude=req.latitude,
        longitude=req.longitude,
        taluka_hint=req.taluka,
        soil_override=req.soil_override
    )
    soil_profile = spatial_result["soil"]

    # 2. Live NOAA ENSO Status + Scenario Override
    enso_data = dict(fetch_live_oni())
    impact_konkan = dict(enso_data.get("impact_konkan", {}))
    scen = (req.climate_scenario or "live").lower()
    if scen == "normal":
        rainfall_deficit = 0.0
        is_el_nino_flag = 0
        enso_data["oni_anomaly"] = 0.0
        enso_data["severity_score"] = 0.15
        enso_data["category"] = "ENSO Neutral (Simulated Normal Monsoon)"
        impact_konkan["rainfall_deficit_pct"] = 0.0
        enso_data["impact_konkan"] = impact_konkan
    elif scen == "elnino":
        rainfall_deficit = 25.0
        is_el_nino_flag = 1
        enso_data["oni_anomaly"] = 1.6
        enso_data["severity_score"] = 0.80
        enso_data["category"] = "Simulated El Niño (25% Deficit)"
        impact_konkan["rainfall_deficit_pct"] = 25.0
        enso_data["impact_konkan"] = impact_konkan
    elif scen == "severe":
        rainfall_deficit = 45.0
        is_el_nino_flag = 1
        enso_data["oni_anomaly"] = 2.4
        enso_data["severity_score"] = 0.95
        enso_data["category"] = "Simulated Severe Drought (45% Deficit)"
        impact_konkan["rainfall_deficit_pct"] = 45.0
        enso_data["impact_konkan"] = impact_konkan
    else:
        rainfall_deficit = impact_konkan.get("rainfall_deficit_pct", 0.0)
        is_el_nino_flag = 1 if enso_data.get("oni_anomaly", 0.0) >= 0.5 else 0

    district_rainfall_mm = DISTRICT_ANNUAL_RAINFALL_MM.get(spatial_result["district"], 3000.0)

    # 2b. Live XGBoost + SHAP Aquifer Recharge ML Prediction
    ml_prediction = predict_recharge_potential(
        latitude=req.latitude,
        longitude=req.longitude,
        district=spatial_result["district"],
        soil_code=soil_profile["soil_code"],
        annual_rainfall_mm=round(district_rainfall_mm * (1.0 - rainfall_deficit / 100.0), 1),
        is_el_nino=is_el_nino_flag,
    )

    # 3. Live Open-Meteo Agro Weather & Soil Moisture
    weather_data = fetch_live_weather(req.latitude, req.longitude)

    # 4. Live APMC Mandi Prices
    mandi_data = fetch_live_mandi_prices()

    # 5. Live Rational Hydrology & Farm Pond Sizing (Q = C × I × A)
    water_budget = calculate_water_budget(
        acres=req.acres,
        gunthas=req.gunthas,
        soil_profile=soil_profile,
        annual_rainfall_mm=district_rainfall_mm,
        rainfall_deficit_pct=rainfall_deficit,
        existing_water_source=req.water_source
    )
    farm_pond_cost = water_budget["structures"]["farm_pond"]["costs"]["total_estimated_inr"]

    # 6. Live Crop Recommendations & Yields under ENSO
    crop_recommendations = recommend_crops(
        acres=req.acres,
        gunthas=req.gunthas,
        soil_profile=soil_profile,
        enso_data=enso_data,
        season=req.season,
        water_source=req.water_source,
        farming_goal=req.farming_goal
    )

    # Flatten selected crops for the chosen season for economic calculation
    chosen_season_key = f"{req.season}_monsoon" if req.season == "kharif" else f"{req.season}_post_monsoon" if req.season == "rabi" else "perennial_horticulture"
    selected_crops = crop_recommendations["recommendations"].get(chosen_season_key, [])
    if not selected_crops:
        selected_crops = crop_recommendations["recommendations"]["kharif_monsoon"]

    # 7. Live Financials, Mandi Revenue & Risk Calculation
    financials = calculate_farm_financials(
        acres=req.acres,
        gunthas=req.gunthas,
        recommended_crops=selected_crops,
        live_mandi=mandi_data,
        enso_data=enso_data,
        farm_pond_cost=farm_pond_cost
    )

    # 8. Live Maharashtra Government Subsidy Matcher
    subsidies = match_subsidies(
        acres=req.acres,
        gunthas=req.gunthas,
        farm_pond_cost=farm_pond_cost,
        has_orchard=True,
        water_source=req.water_source
    )

    return {
        "status": "success",
        "generated_at": pd.Timestamp.now().isoformat(),
        "input_profile": {
            "latitude": req.latitude,
            "longitude": req.longitude,
            "taluka": spatial_result["taluka"],
            "district": spatial_result["district"],
            "acres": req.acres,
            "gunthas": req.gunthas,
            "total_acres": round(req.acres + (req.gunthas / 40.0), 2),
            "water_source": req.water_source,
            "season": req.season,
            "farming_goal": req.farming_goal,
            "climate_scenario": scen
        },
        "spatial_diagnostic": spatial_result,
        "ml_prediction": ml_prediction,
        "climate_live": {
            "enso": enso_data,
            "local_weather": weather_data
        },
        "water_and_recharge": water_budget,
        "crop_intelligence": crop_recommendations,
        "financial_economics": financials,
        "government_subsidies": subsidies
    }


@app.post("/api/farmer/scenario-simulate")
def scenario_simulate(req: ScenarioSimulateRequest) -> dict:
    """Interactive Real-Time El Niño Stress Slider.
    Simulates custom rainfall deficits and recalculates runoff, crop yield, and revenue on the fly.
    """
    soil_profile = SOIL_PROFILES.get(req.soil_code, SOIL_PROFILES["laterite_jambha"])
    
    water_budget = calculate_water_budget(
        acres=req.acres,
        gunthas=req.gunthas,
        soil_profile=soil_profile,
        annual_rainfall_mm=req.normal_rainfall_mm,
        rainfall_deficit_pct=req.el_nino_stress_pct,
        existing_water_source=req.water_source
    )

    # Dynamic yield attenuation factor
    yield_retention = max(0.40, 1.0 - (req.el_nino_stress_pct / 100.0 * 0.85))
    total_acres = round(req.acres + (req.gunthas / 40.0), 2)
    normal_net_profit = int(total_acres * 68000)
    simulated_profit = int(normal_net_profit * (yield_retention * 1.05)) # modest price bounce in dry years

    aquifer_drop_m = round(req.el_nino_stress_pct * 0.11, 1)
    drying_weeks_earlier = int(round(req.el_nino_stress_pct * 0.16))

    if req.el_nino_stress_pct == 0:
        action_text = "Normal Monsoon: High aquifer saturation. Dug wells will sustain until late March. Standard crop varieties (Wada Kolam, Karjat-3) recommended."
    elif req.el_nino_stress_pct <= 25:
        action_text = f"Moderate El Niño ({int(req.el_nino_stress_pct)}% Deficit): Monsoon breaks in July/August. Aquifer will deplete {drying_weeks_earlier} weeks earlier (by late January). Switch to Karjat-184 and save 10 Lakh Liters in a lined farm pond."
    else:
        action_text = f"Severe El Niño ({int(req.el_nino_stress_pct)}% Deficit): Critical drought alert! Wells will dry up by mid-December. Water table plunges by {aquifer_drop_m}m. Lined Shet Tale and Jalkund drip are compulsory to save orchards."

    return {
        "status": "success",
        "simulated_deficit_pct": req.el_nino_stress_pct,
        "simulated_annual_rainfall_mm": water_budget["rainfall_scenario"]["effective_rainfall_mm"],
        "harvestable_runoff_m3": water_budget["hydrology"]["total_harvestable_runoff_m3"],
        "harvestable_runoff_lakh_liters": water_budget["hydrology"]["total_harvestable_runoff_lakh_liters"],
        "relative_crop_yield_pct": round(yield_retention * 100, 1),
        "emergency_irrigation_demand_m3": round(water_budget["hydrology"]["crop_seasonal_demand_m3"] * (req.el_nino_stress_pct / 100.0), 1),
        "aquifer_water_table_drop_meters": aquifer_drop_m,
        "aquifer_drying_weeks_earlier": drying_weeks_earlier,
        "simulated_net_profit_inr": simulated_profit,
        "action_guidance": action_text,
        "farm_pond_adequacy": (
            "Fully Adequate (शेततळे पूर्णतः पुरेसे आहे)" 
            if water_budget["structures"]["farm_pond"]["storage_capacity_m3"] >= (water_budget["hydrology"]["crop_seasonal_demand_m3"] * 0.25)
            else "Supplemental Well/Lift Needed"
        )
    }


@app.post("/api/farmer/export-dossier", response_class=HTMLResponse)
def export_dossier(req: ExportDossierRequest) -> str:
    """Generate a clean, printable HTML report card / dossier in English or Marathi."""
    data = req.diagnose_payload
    p = data.get("input_profile", {})
    s = data.get("spatial_diagnostic", {})
    soil = s.get("soil", {})
    w = data.get("water_and_recharge", {})
    h = w.get("hydrology", {})
    pond = w.get("structures", {}).get("farm_pond", {})
    fin = data.get("financial_economics", {})
    agg = fin.get("aggregate_summary", {})
    enso = data.get("climate_live", {}).get("enso", {})
    weather = data.get("climate_live", {}).get("local_weather", {})
    cur_weather = weather.get("current", {})
    subs = data.get("government_subsidies", {})

    is_mr = req.language == "mr"

    title = "कोकण कृषी AI - शेतकरी सल्लागार अहवाल" if is_mr else "Konkan Krishi AI - Farmer Advisory Dossier"
    district_lbl = s.get("district", "Ratnagiri")
    taluka_lbl = s.get("taluka", "Ratnagiri")
    acres_str = f"{p.get('acres', 1)} Acres, {p.get('gunthas', 0)} Gunthas ({p.get('total_acres', 1)} Total Acres)"

    # HTML template with clean printable styling
    html = f"""<!DOCTYPE html>
<html lang="{req.language}">
<head>
  <meta charset="UTF-8">
  <title>{title}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color: #1f2937; margin: 30px; line-height: 1.5; }}
    .header {{ border-bottom: 3px solid #059669; padding-bottom: 12px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; }}
    .logo {{ font-size: 24px; font-weight: bold; color: #065f46; }}
    .badge {{ background: #ecfdf5; color: #065f46; padding: 4px 12px; border-radius: 9999px; font-size: 13px; font-weight: 600; border: 1px solid #a7f3d0; }}
    .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; margin-bottom: 20px; }}
    .card {{ background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 8px; padding: 16px; }}
    .card h3 {{ margin-top: 0; color: #111827; font-size: 16px; border-bottom: 1px solid #e5e7eb; padding-bottom: 6px; }}
    .metric {{ display: flex; justify-content: space-between; margin-bottom: 6px; font-size: 14px; }}
    .metric-val {{ font-weight: 600; color: #0f172a; }}
    .highlight {{ background: #eff6ff; border-left: 4px solid #3b82f6; padding: 12px; margin-bottom: 20px; border-radius: 4px; }}
    .table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }}
    .table th, .table td {{ border: 1px solid #e5e7eb; padding: 8px; text-align: left; }}
    .table th {{ background: #f3f4f6; font-weight: 600; }}
    .btn-print {{ background: #059669; color: white; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; font-size: 14px; font-weight: bold; }}
    @media print {{ .btn-print {{ display: none; }} body {{ margin: 0; }} }}
  </style>
</head>
<body>
  <div class="header">
    <div>
      <div class="logo">🌿 {title}</div>
      <div style="color: #6b7280; font-size: 13px;">Generated on {pd.Timestamp.now().strftime('%d %B %Y')} | Live Climatology & APMC Sourced</div>
    </div>
    <div>
      <button class="btn-print" onclick="window.print()">🖨️ Print / Save as PDF</button>
    </div>
  </div>

  <div class="highlight">
    <strong>📍 {'शेतकरी प्रोफाइल' if is_mr else 'Farm Profile'}:</strong> {taluka_lbl}, {district_lbl} | <strong>{'जमीन क्षेत्र' if is_mr else 'Landholding'}:</strong> {acres_str} | <strong>{'पाणी स्त्रोत' if is_mr else 'Water Asset'}:</strong> {p.get('water_source')} | <strong>{'हवामान स्थिती' if is_mr else 'Live ENSO Mode'}:</strong> {enso.get('category')}
  </div>

  <div class="grid">
    <div class="card">
      <h3>🌱 {'माती व भूजल विश्लेषण' if is_mr else 'Soil & Hydrogeology Audit'}</h3>
      <div class="metric"><span>{'मातीचा प्रकार' if is_mr else 'Soil Classification'}:</span> <span class="metric-val">{soil.get('name_mr' if is_mr else 'name_en')}</span></div>
      <div class="metric"><span>{'सामू (pH)' if is_mr else 'Soil Reaction (pH)'}:</span> <span class="metric-val">{soil.get('ph_range')}</span></div>
      <div class="metric"><span>{'पाणी पाझरण्याचा वेग' if is_mr else 'Percolation Rate'}:</span> <span class="metric-val">{soil.get('infiltration_rate_mm_hr')} mm/hr</span></div>
      <div class="metric"><span>{'भूजल संभाव्यता' if is_mr else 'Aquifer Yield Prospect'}:</span> <span class="metric-val">{s.get('groundwater_prospect')}</span></div>
      <div class="metric"><span>{'कृषी-हवामान विभाग' if is_mr else 'Agro-Climatic Zone'}:</span> <span class="metric-val">{s.get('agro_climatic_zone')}</span></div>
    </div>

    <div class="card">
      <h3>🌦️ {'थेट हवामान व एल निनो इशारा' if is_mr else 'Live Weather & El Niño Stress'}</h3>
      <div class="metric"><span>{'सध्याचे तापमान' if is_mr else 'Live Temperature'}:</span> <span class="metric-val">{cur_weather.get('temperature_c')}°C ({cur_weather.get('condition')})</span></div>
      <div class="metric"><span>{'हवेतील आर्द्रता' if is_mr else 'Relative Humidity'}:</span> <span class="metric-val">{cur_weather.get('humidity_pct')}%</span></div>
      <div class="metric"><span>{'७ दिवसांचा पाऊस अंदाज' if is_mr else '7-Day Forecast Rain'}:</span> <span class="metric-val">{weather.get('forecast_7day', {}).get('total_rainfall_mm')} mm</span></div>
      <div class="metric"><span>{'मुळांच्या थरातील ओलावा' if is_mr else 'Root-Zone Soil Moisture'}:</span> <span class="metric-val">{weather.get('soil_moisture', {}).get('rootzone_7_to_28cm_m3m3')} m³/m³</span></div>
      <div class="metric"><span>{'मान्सून खंड पडण्याची शक्यता' if is_mr else 'Dry Spell Probability'}:</span> <span class="metric-val" style="color: #dc2626;">{enso.get('impact_konkan', {}).get('dry_spell_prob_pct')}%</span></div>
    </div>
  </div>

  <div class="grid">
    <div class="card">
      <h3>💧 {'शेततळे व जलसंधारण रचना' if is_mr else 'Water Budget & Farm Pond Sizing'}</h3>
      <div class="metric"><span>{'एकूण वाहून जाणारे पाणी' if is_mr else 'Harvestable Farm Runoff'}:</span> <span class="metric-val">{h.get('total_harvestable_runoff_lakh_liters')} Lakh Liters ({h.get('total_harvestable_runoff_m3')} m³)</span></div>
      <div class="metric"><span>{'शिफारस केलेले शेततळे' if is_mr else 'Pond Dimensions'}:</span> <span class="metric-val">{pond.get('dimensions', {}).get('top_length_m')}m × {pond.get('dimensions', {}).get('top_width_m')}m × {pond.get('dimensions', {}).get('depth_m')}m</span></div>
      <div class="metric"><span>{'शेततळ्याची साठवणूक क्षमता' if is_mr else 'Pond Capacity'}:</span> <span class="metric-val">{pond.get('storage_capacity_lakh_liters')} Lakh Liters</span></div>
      <div class="metric"><span>{'संरक्षित सिंचन पाळ्या' if is_mr else 'Protective Irrigations'}:</span> <span class="metric-val">{pond.get('protective_irrigations_provided')} rounds</span></div>
      <div class="metric"><span>{'अपेक्षित खर्च (खोदकाम + अस्तरीकरण)' if is_mr else 'Total Pond Cost'}:</span> <span class="metric-val">₹{pond.get('costs', {}).get('total_estimated_inr', 0):,}</span></div>
    </div>

    <div class="card">
      <h3>💰 {'बाजारभाव व नफा अंदाज (APMC Mandi)' if is_mr else 'Market Economics & Profits'}</h3>
      <div class="metric"><span>{'एकूण लागवड खर्च' if is_mr else 'Total Cultivation Investment'}:</span> <span class="metric-val">₹{agg.get('total_cultivation_investment_inr', 0):,}</span></div>
      <div class="metric"><span>{'सर्वसाधारण वर्षातील निव्वळ नफा' if is_mr else 'Normal Year Net Profit'}:</span> <span class="metric-val" style="color: #059669;">₹{agg.get('normal_year_net_profit_inr', 0):,}</span></div>
      <div class="metric"><span>{'एल निनो वर्षातील निव्वळ नफा' if is_mr else 'El Niño Net Profit'}:</span> <span class="metric-val" style="color: #d97706;">₹{agg.get('elnino_year_net_profit_inr', 0):,}</span></div>
      <div class="metric"><span>{'पाणी टंचाई जोखीम' if is_mr else 'Drought Risk Margin'}:</span> <span class="metric-val">{agg.get('drought_risk_margin_pct')}%</span></div>
      <div class="metric"><span>{'शेततळे परतफेड कालावधी' if is_mr else 'Pond Capital Payback'}:</span> <span class="metric-val">{agg.get('farm_pond_capital_payback_years')} years</span></div>
    </div>
  </div>

  <div class="card" style="margin-bottom: 20px;">
    <h3>🌾 {'शिफारस केलेली पिके व बाजारभाव' if is_mr else 'Recommended Crop Portfolio & Live Mandi Benchmarks'}</h3>
    <table class="table">
      <thead>
        <tr>
          <th>{'पीक' if is_mr else 'Crop'}</th>
          <th>{'कालावधी' if is_mr else 'Duration'}</th>
          <th>{'अपेक्षित उत्पादन (सामान्य)' if is_mr else 'Yield (Normal)'}</th>
          <th>{'अपेक्षित उत्पादन (एल निनो)' if is_mr else 'Yield (El Niño)'}</th>
          <th>{'थेट APMC बाजारभाव' if is_mr else 'Live Mandi Price'}</th>
          <th>{'लागवड खर्च/एकर' if is_mr else 'Cost/Acre'}</th>
        </tr>
      </thead>
      <tbody>
        {"".join(f"<tr><td><strong>{c.get('crop_name_mr' if is_mr else 'crop_name')}</strong></td><td>{c.get('pricing', {}).get('unit')}</td><td>{c.get('normal_scenario', {}).get('expected_yield')}</td><td style='color:#dc2626;'>{c.get('elnino_scenario', {}).get('expected_yield')}</td><td>₹{c.get('pricing', {}).get('live_modal_price'):,} / {c.get('pricing', {}).get('unit')}</td><td>₹{c.get('costs', {}).get('cost_per_acre', 0):,}</td></tr>" for c in fin.get('crops_evaluated', []))}
      </tbody>
    </table>
  </div>

  <div class="card">
    <h3>🏛️ {'शासकीय योजना व अनुदान' if is_mr else 'Maharashtra Government Subsidies & Benefits'}</h3>
    <table class="table">
      <thead>
        <tr>
          <th>{'योजनेचे नाव' if is_mr else 'Scheme Name'}</th>
          <th>{'पात्र अनुदान' if is_mr else 'Eligible Subsidy'}</th>
          <th>{'शेतकरी हिस्सा' if is_mr else 'Farmer Share'}</th>
          <th>{'आवश्यक कागदपत्रे' if is_mr else 'Required Documents'}</th>
          <th>{'पोर्टल' if is_mr else 'Application'}</th>
        </tr>
      </thead>
      <tbody>
        {"".join(f"<tr><td><strong>{sch.get('name_mr' if is_mr else 'name_en')}</strong><br><small style='color:#6b7280;'>{sch.get('benefit_details')}</small></td><td style='color:#059669; font-weight:bold;'>₹{sch.get('subsidy_amount_inr', 0):,}</td><td>₹{sch.get('farmer_out_of_pocket_inr', 0):,}</td><td>{', '.join(sch.get('required_documents', [])[:3])}</td><td><a href='{sch.get('application_portal')}' target='_blank'>MahaDBT Portal</a></td></tr>" for sch in subs.get('eligible_schemes', []))}
      </tbody>
    </table>
  </div>
</body>
</html>"""
    return html


# ---------------------------------------------------------
# Legacy GeoJSON Map Endpoints (Strictly bounded to Konkan)
# ---------------------------------------------------------

@lru_cache(maxsize=1)
def _konkan_spatial_dataset() -> gpd.GeoDataFrame:
    path = OUTPUT_DIR / "spatial_dataset.geojson"
    if path.exists():
        df = gpd.read_file(path)
        # Filter to Konkan districts only
        k_df = df[df["district"].isin(KONKAN_DISTRICTS)].copy()
        return k_df
    return gpd.GeoDataFrame()


@app.get("/api/recharge/map")
def get_recharge_map():
    """Return Konkan recharge features in GeoJSON format."""
    df = _konkan_spatial_dataset()
    if df.empty:
        # Fall back to admin boundary centroids for Konkan
        admin = gpd.read_file(DATA_DIR / "admin_boundary.geojson")
        k_admin = admin[admin["DTENAME"].isin(KONKAN_DISTRICTS)]
        return json.loads(k_admin.to_json())
    return json.loads(df.to_json())
