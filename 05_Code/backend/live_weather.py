"""Live Open-Meteo Agro-Weather and Soil Moisture API Connector.
Fetches hyper-local real-time weather, 7-day precipitation forecast, and root-zone soil moisture.
"""

from __future__ import annotations
import json
import time
import urllib.request
import urllib.parse
from typing import Any, Dict

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

# In-memory cache keyed by rounded lat, lon (30 min TTL)
_WEATHER_CACHE: Dict[str, tuple[float, Dict[str, Any]]] = {}
CACHE_TTL_SECONDS = 1800  # 30 minutes


def fetch_live_weather(latitude: float, longitude: float) -> Dict[str, Any]:
    """Fetch live agricultural weather and root-zone soil moisture from Open-Meteo."""
    global _WEATHER_CACHE

    cache_key = f"{round(latitude, 2)}_{round(longitude, 2)}"
    now = time.time()
    if cache_key in _WEATHER_CACHE:
        ts, data = _WEATHER_CACHE[cache_key]
        if (now - ts) < CACHE_TTL_SECONDS:
            return data

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,et0_fao_evapotranspiration",
        "hourly": "soil_temperature_0cm,soil_moisture_0_to_7cm,soil_moisture_7_to_28cm",
        "timezone": "auto",
        "forecast_days": 7
    }

    query_str = urllib.parse.urlencode(params)
    full_url = f"{OPEN_METEO_URL}?{query_str}"

    try:
        req = urllib.request.Request(
            full_url,
            headers={"User-Agent": "Mozilla/5.0 (KonkanKrishiAI Agro Weather Engine)"}
        )
        with urllib.request.urlopen(req, timeout=12) as response:
            payload = json.loads(response.read().decode("utf-8"))

        parsed = _process_weather_payload(payload, latitude, longitude)
        _WEATHER_CACHE[cache_key] = (now, parsed)
        return parsed
    except Exception as e:
        return _fallback_weather(latitude, longitude, str(e))


def _process_weather_payload(raw: dict, lat: float, lon: float) -> Dict[str, Any]:
    current = raw.get("current", {})
    daily = raw.get("daily", {})
    hourly = raw.get("hourly", {})

    temp_c = current.get("temperature_2m", 28.0)
    humidity = current.get("relative_humidity_2m", 75.0)
    precip_now = current.get("precipitation", 0.0)
    wind_kmh = current.get("wind_speed_10m", 12.0)
    wcode = current.get("weather_code", 0)

    # Hourly soil moisture: take the latest available hour
    soil_0_7_arr = hourly.get("soil_moisture_0_to_7cm", [])
    soil_7_28_arr = hourly.get("soil_moisture_7_to_28cm", [])
    soil_m_top = soil_0_7_arr[-1] if soil_0_7_arr else 0.22
    soil_m_root = soil_7_28_arr[-1] if soil_7_28_arr else 0.26

    # 7-day daily forecast summary
    daily_dates = daily.get("time", [])
    max_temps = daily.get("temperature_2m_max", [])
    min_temps = daily.get("temperature_2m_min", [])
    precip_sums = daily.get("precipitation_sum", [])
    precip_probs = daily.get("precipitation_probability_max", [])
    et0_sums = daily.get("et0_fao_evapotranspiration", [])

    total_forecast_rain_mm = round(sum(precip_sums), 1) if precip_sums else 0.0
    avg_et0 = round(sum(et0_sums) / len(et0_sums), 2) if et0_sums else 3.5

    # Diagnose soil moisture & drought stress
    moisture_status, alert_msg = _diagnose_moisture(soil_m_root, total_forecast_rain_mm)

    days = []
    for i in range(min(7, len(daily_dates))):
        days.append({
            "date": daily_dates[i],
            "temp_max": max_temps[i] if i < len(max_temps) else None,
            "temp_min": min_temps[i] if i < len(min_temps) else None,
            "rain_mm": precip_sums[i] if i < len(precip_sums) else 0.0,
            "rain_prob_pct": precip_probs[i] if i < len(precip_probs) else 0,
            "et0_mm": et0_sums[i] if i < len(et0_sums) else 3.5
        })

    return {
        "status": "success",
        "is_live": True,
        "source": "Open-Meteo Agro Climatology API",
        "coordinates": {"latitude": lat, "longitude": lon},
        "current": {
            "temperature_c": temp_c,
            "humidity_pct": humidity,
            "current_rain_mm": precip_now,
            "wind_speed_kmh": wind_kmh,
            "condition": _weather_desc(wcode)
        },
        "soil_moisture": {
            "topsoil_0_to_7cm_m3m3": soil_m_top,
            "rootzone_7_to_28cm_m3m3": soil_m_root,
            "moisture_status": moisture_status,
            "advisory": alert_msg
        },
        "forecast_7day": {
            "total_rainfall_mm": total_forecast_rain_mm,
            "avg_daily_et0_mm": avg_et0,
            "daily": days
        }
    }


def _diagnose_moisture(root_moisture: float, forecast_rain_7d: float) -> tuple[str, str]:
    if root_moisture < 0.15:
        if forecast_rain_7d < 5.0:
            return "Severe Stress (तीव्र पाणी ताण)", "Root zone moisture is critically low (<15%). Immediate protective irrigation required from farm pond or well."
        else:
            return "Low Moisture - Rain Expected", "Root zone dry, but rain is forecast within the week. Delay non-critical irrigation."
    elif root_moisture < 0.25:
        return "Moderate Moisture (मध्यम ओलावा)", "Adequate for established orchards, but young grafts and pulses require light irrigation within 48 hours."
    else:
        return "Optimal Root Moisture (उत्कृष्ट ओलावा)", "Sufficient moisture in root zone. No immediate supplementary irrigation required."


def _weather_desc(code: int) -> str:
    descriptions = {
        0: "Clear Sky (निरभ्र आकाश)",
        1: "Mainly Clear",
        2: "Partly Cloudy (अंशतः ढगाळ)",
        3: "Overcast (ढगाळ)",
        45: "Foggy (धुके)",
        51: "Light Drizzle (हलकी रिमझिम)",
        61: "Slight Rain (हलका पाऊस)",
        63: "Moderate Rain (मध्यम पाऊस)",
        65: "Heavy Monsoon Rain (मुसळधार पाऊस)",
        80: "Rain Showers (पावसाच्या सरी)",
        81: "Moderate Showers",
        82: "Violent Rain Showers (जोरदार सरी)",
        95: "Thunderstorm (विजांसह वादळी पाऊस)"
    }
    return descriptions.get(code, "Cloudy / Humid")


def _fallback_weather(lat: float, lon: float, error_msg: str) -> Dict[str, Any]:
    return {
        "status": "fallback",
        "error": error_msg,
        "is_live": False,
        "source": "Open-Meteo (Cached Baseline)",
        "coordinates": {"latitude": lat, "longitude": lon},
        "current": {
            "temperature_c": 28.5,
            "humidity_pct": 78,
            "current_rain_mm": 0.0,
            "wind_speed_kmh": 14.0,
            "condition": "Partly Cloudy (अंशतः ढगाळ)"
        },
        "soil_moisture": {
            "topsoil_0_to_7cm_m3m3": 0.21,
            "rootzone_7_to_28cm_m3m3": 0.24,
            "moisture_status": "Moderate Moisture (मध्यम ओलावा)",
            "advisory": "Adequate for established crops. Monitor dry spell indicators."
        },
        "forecast_7day": {
            "total_rainfall_mm": 12.5,
            "avg_daily_et0_mm": 3.8,
            "daily": []
        }
    }

