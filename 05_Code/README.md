# Konkan Krishi AI (कोकण कृषी AI)
## End-to-End Climate-Resilient Agricultural & Water Intelligence Platform for Konkan Farmers

**Konkan Krishi AI** is a 100% dynamic, live API-driven agricultural, hydrogeological, and economic intelligence system built exclusively for the **Konkan Agro-Climatic Zone** of Maharashtra (covering **Palghar, Thane, Raigad, Ratnagiri, and Sindhudurg** across all 46 Talukas).

---

## 🌟 What the Platform Does

1. **Farmer & Land Intake (Acres & Gunthas):**
   - Supports landholding in traditional units: **Acres and Gunthas** ($1\text{ Acre} = 40\text{ Gunthas}$).
   - Integrates existing water assets (Rainfed, Open Well, Borewell, Farm Pond, River Lift).

2. **Live NOAA CPC El Niño (ENSO) Engine:**
   - Real-time connection to NOAA Climate Prediction Center (`https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt`).
   - Dynamically calculates monsoon onset delays, mid-season dry-spell risks, and groundwater depletion advancement.

3. **Live Open-Meteo Agro Weather & Soil Moisture:**
   - Real-time hyper-local temperature, relative humidity, wind, and 7-day precipitation forecasts.
   - Live multi-depth soil moisture diagnostics ($0-7\text{ cm}$ topsoil and $7-28\text{ cm}$ root zone) with emergency drought warnings.

4. **Live On-the-Fly Geospatial & Soil Diagnostics:**
   - Real-time point-in-polygon queries over NBSS&LUP soil vectors, SRTM/CartoDEM slope, and CGWB groundwater prospects:
     - **Jambha (Deep Laterite Red Soil):** Acidic, high percolation, optimal for Alphonso Mango, Cashew, and Spices.
     - **Kali / Gaal (Riverine Clay Loam):** High water retention, optimal for high-yielding Paddy and winter vegetables.
     - **Retad / Kharland (Coastal Sandy Alluvial):** Salinity management, optimal for Coconut, Arecanut, and salt-tolerant rice.

5. **Parametric Water Budgeting & Hydraulic Sizing:**
   - Rational Method runoff calculation: $Q = C \times I \times A$.
   - Sizing of **Plastic-Lined Farm Ponds (*Shet Tale*)** with exact excavation specs, 1:1.5 side slope, and 500-micron UV geomembrane area ($m^2$).
   - Sizing of **Jalkunds** (45,000-liter orchard survival tanks) and Continuous Contour Trenches (CCT).

6. **End-to-End Adaptive Crop Matrix:**
   - **Kharif:** Drought-tolerant short-duration rice (*Karjat-184*, *Ratnagiri-1*) vs premium (*Wada Kolam*, *Karjat-3*), plus Finger Millet (*Nachani* / *Ragi* Dapoli-1).
   - **Rabi:** Zero-tillage relay sowing of *Konkan Wal*, *Kulith* (Horsegram), and cash crops (*Watermelon*, *Sweet Corn*).
   - **Horticulture:** Alphonso Mango (*Hapus*), Cashew (*Vengurla-4/7*), Coconut (*Pratap*), and Spices.
   - Dynamic week-by-week cultivation and anti-stress foliar spray advisory (Cultar timing, potassium nitrate).

7. **Live Maharashtra APMC Mandi Market Economics:**
   - Live wholesale modal prices from **APMC Vashi**, **APMC Kalyan**, **APMC Ratnagiri**, and **APMC Mangaon**, backed by official MSP floors.
   - Dynamic calculations of itemized cultivation costs per acre, gross revenues, and net profits under Normal vs. El Niño stress scenarios.
   - Capital payback period calculation for farm pond investments.

8. **Maharashtra Government Subsidy Navigator:**
   - Instant algorithmic eligibility matching for:
     - **Magel Tyala Shet Tale (मागेल त्याला शेततळे)** (Up to ₹75,000 excavation + ₹75,000 plastic lining).
     - **Bhausaheb Fundkar Fruit Plantation Scheme** (100% subsidy over 3 years for mango, cashew, coconut).
     - **PMKSY - Per Drop More Crop** (55% drip & micro-irrigation subsidy).

9. **Bilingual Farmer Advisory Dossier:**
   - 1-click printable / PDF report card in **English** and **Marathi (मराठी)**.

---

## 🚀 How to Run the Platform

### 1. Start the FastAPI Live Backend

```bash
source .venv/bin/activate
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

The API will be live at `http://127.0.0.1:8000`. You can inspect interactive Swagger documentation at `http://127.0.0.1:8000/docs`.

### 2. Start the Frontend Dashboard

In a second terminal:

```bash
cd multi_district_recharge_website/website
python3 -m http.server 8080
```

Open `http://127.0.0.1:8080/` in your browser.

---

## 📡 Live API Endpoints

- `GET /api/health` — Service health and Konkan scope verification.
- `GET /api/konkan/talukas` — Catalog of all 46 Konkan talukas across 5 districts with centroid coordinates.
- `GET /api/live/enso` — Live NOAA CPC Oceanic Niño Index (ONI) and ENSO category.
- `GET /api/live/weather?lat={lat}&lon={lon}` — Live Open-Meteo agro weather, 7-day rain forecast, and multi-depth soil moisture.
- `GET /api/live/mandi` — Live wholesale APMC market prices across Maharashtra and MSP baselines.
- `POST /api/farmer/diagnose` — Master end-to-end diagnostic pipeline.
- `POST /api/farmer/scenario-simulate` — Interactive real-time El Niño stress simulator.
- `POST /api/farmer/export-dossier` — Generates a printable HTML dossier in English or Marathi.

---

## 🧪 Run Automated Tests

```bash
python3 -m pytest tests/test_konkan_farmer_api.py -v
```
