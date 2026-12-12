<div align="center">

<img src="05_Code/assets/somaiya_logo.png" alt="K J Somaiya Institute of Technology" height="90">

# 🌾 Konkan Krishi AI (कोकण कृषी AI)

### AI-Driven Aquifer Recharge Potential Mapping Using GIS and Historical El Niño Rainfall Data via XGBoost

*End-to-End Climate-Resilient Agricultural & Water Intelligence Platform for Konkan Farmers*

[![Tests](https://github.com/VinayakSaindane/Al-Driven-Aquifer-Recharge/actions/workflows/tests.yml/badge.svg)](https://github.com/VinayakSaindane/Al-Driven-Aquifer-Recharge/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![XGBoost](https://img.shields.io/badge/XGBoost-Classifier-EC6E00?logo=xgboost&logoColor=white)](https://xgboost.readthedocs.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Leaflet](https://img.shields.io/badge/Leaflet-GIS%20Map-199900?logo=leaflet&logoColor=white)](https://leafletjs.com/)

**Project Based Learning (PBL · Semester V) · Department of Artificial Intelligence and Data Science**<br>
**K J Somaiya Institute of Technology, Mumbai · Academic Year 2026–27**

[📄 Report](03_Report/Konkan_Krishi_AI_Report.pdf) · [📝 Paper](06_Research_Paper/Konkan_Krishi_AI_IEEE_Paper.pdf) · [🖼️ Poster](07_Poster/Konkan_Krishi_AI_Poster.pdf) · [📊 Slides](04_PPT/Konkan_Krishi_AI_Presentation.pptx) · [🚀 Run it](#-getting-started--commands)

<img src="docs/screenshots/01_dashboard_overview.png" alt="Konkan Krishi AI dashboard overview" width="90%">

</div>

---

## 👥 Team

<div align="center">

| Name | Roll No. | Class |
|:----:|:--------:|:-----:|
| **Drashti Gudhka** | 53 | T.Y. B.Tech, Division B |
| **Vinayak Saindane** | 69 | T.Y. B.Tech, Division B |
| **Meet Patel** | 72 | T.Y. B.Tech, Division B |

**Project Guide:** Dr. Vaishali Wadhe &nbsp;|&nbsp; **Group No.:** 22

</div>

---

## 📑 Table of Contents

- [Project Summary & Real-World Use Case](#-project-summary--real-world-use-case)
- [Datasets & Live APIs (With Official Links)](#-datasets--live-apis-with-official-links)
- [How It Works & Processing Pipeline](#-how-it-works--processing-pipeline)
- [Model Evaluation Results](#-model-evaluation-results)
- [Getting Started & Commands](#-getting-started--commands)
- [API Endpoints & Routing](#-api-endpoints--routing)
- [Repository Structure](#-repository-structure)
- [Tech Stack](#-tech-stack)
- [Limitations](#-limitations)
- [Citation](#-citation)
- [License](#-license)
- [Acknowledgements](#-acknowledgements)

---

## 🔍 Project Summary & Real-World Use Case

Groundwater is a critical freshwater source for agriculture in the **Konkan Agro-Climatic Zone** of Maharashtra (**Palghar, Thane, Raigad, Ratnagiri, and Sindhudurg** across all **46 Talukas**). Although Konkan receives **2,400–3,350 mm** of monsoon rain in four months, steep coastal slopes and porous laterite (*Jambha*) / fractured Deccan basalt cause rapid surface runoff and subsurface drainage into sea creeks—leaving open wells and borewells dry by January–February, especially during **El Niño** deficit years.

**Konkan Krishi AI** solves this for individual farmers in one unified workflow:
1. **Identifies Aquifer Recharge Potential (XGBoost + SHAP):** Given a farmer's Taluka or GPS coordinates, it queries GIS hydrogeology layers and runs a trained `XGBClassifier` (`gis_rainfall_elnino`) with SHAP feature attribution to classify recharge suitability (`High` / `Moderate` / `Low`).
2. **Recommends the Right Water Structure:**
   - **If the farmer has an Open Well / Borewell:** Sizes a **3-tier graded basalt & sand Recharge Filter Chamber** (`well_recharge_filter`) to inject clean monsoon runoff into underground rock fractures, extending summer irrigation.
   - **If the farmer is Rainfed / on porous Laterite (*Jambha*) soil:** Sizes an impermeable **500-micron UV plastic-lined Farm Pond (*Shet Tale*)** + **Jalkund** using the Rational Method ($Q = C \times I \times A$), or recommends a **New Dug-Well** with 100% subsidy eligibility.
3. **Advises on Crops, Economics & Subsidies:** Combines live **NOAA ONI** (El Niño), **Open-Meteo** 7-day weather & root-zone soil moisture, and **Maharashtra APMC** market prices to recommend drought-resilient crops (*Karjat-184*, *Nachani*, *Konkan Wal*, *Alphonso Mango*, *Cashew*), compute farm pond payback, match MahaDBT schemes (*Magel Tyala Shet Tale*, *Bhausaheb Fundkar*, *PMKSY*), and generate a printable bilingual (**English / मराठी**) dossier & application letter.

---

## 📊 Datasets & Live APIs (With Official Links)

### A. Geospatial & Hydrogeological Datasets (Local GeoJSONs in `05_Code/data/`)

| Dataset | File in Repo | Source Agency | Official Source Link | Role in System |
| :--- | :--- | :--- | :--- | :--- |
| **Administrative Boundaries** | [admin_boundary.geojson](05_Code/data/admin_boundary.geojson) | Survey of India (SOI) / MRSAC | https://mrsac.gov.in/ | District & Taluka point-in-polygon lookup and grid bounding (`EPSG:32643`). |
| **Groundwater Prospects** | [groundwater_prospect.geojson](05_Code/data/groundwater_prospect.geojson) | Central Ground Water Board (CGWB) / NRSC Bhuvan | https://bhuvan.nrsc.gov.in/ | Regional aquifer yield zones (`High` / `Moderate` / `Low`). |
| **Recharge Priority (Target)** | [recharge_priority.geojson](05_Code/data/recharge_priority.geojson) | CGWB NAQUIM / MRSAC | https://cgwb.gov.in/ | Ground-truth `Recharge_priority` class used to train & validate XGBoost. |
| **Recharge Structures** | [recharge_structure.geojson](05_Code/data/recharge_structure.geojson) | GSDA (Groundwater Surveys & Dev. Agency) | https://gsda.maharashtra.gov.in/ | GIS-mapped recommended recharge structures (`Recharge_Str`). |
| **Drainage Network** | [drainage_soi.geojson](05_Code/data/drainage_soi.geojson) | Survey of India (SOI) 1:50k Open Series | https://onlinemaps.surveyofindia.gov.in/ | Computes drainage density ($\text{km/km}^2$) & distance to stream (m). |
| **Lineaments & Faults** | [lineaments.geojson](05_Code/data/lineaments.geojson) | Geological Survey of India (GSI) / NRSC | https://www.gsi.gov.in/ | Computes fracture/lineament density & distance to lineament (m). |
| **Konkan GW Prospects (Web)** | [konkan_gw_prospects.geojson](05_Code/multi_district_recharge_website/website/konkan_gw_prospects.geojson) | Derived from CGWB / MRSAC | https://bhuvan.nrsc.gov.in/ | Lightweight Leaflet.js map overlay for the 5 Konkan districts. |

> **Note on Additional Training Layers:** Full 1 km² spatial feature generation in `backend/pipeline.py` was originally built using additional thematic layers (`soil.geojson` from [NBSS&LUP](https://nbsslup.icar.gov.in/), `slope.geojson` from [SRTM 30m DEM](https://earthexplorer.usgs.gov/), `lithology.geojson` from [GSI](https://www.gsi.gov.in/), `geomorphology.geojson` & `lulc.geojson` from [ISRO Bhuvan](https://bhuvan.nrsc.gov.in/)). Their pre-processed spatial feature grid and trained XGBoost `.joblib` models are included in [05_Code/outputs/backend/](05_Code/outputs/backend/).

### B. Historical Climate & Live External APIs

| Source | Endpoint / File | Official Link | What It Provides |
| :--- | :--- | :--- | :--- |
| **NASA POWER** | [rainfall.csv](05_Code/data/rainfall.csv) / [climate_provenance.json](05_Code/data/climate_provenance.json) | https://power.larc.nasa.gov/api/temporal/monthly/point | Historical monthly/annual `PRECTOTCORR` rainfall (1981–2025). |
| **NOAA CPC ONI** | `backend/live_enso.py` | https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt | Live Oceanic Niño Index (ONI) for El Niño / La Niña stress detection (6h cache). |
| **Open-Meteo Agro API** | `backend/live_weather.py` | https://api.open-meteo.com/v1/forecast | Live temperature, humidity, 7-day rain forecast, $ET_0$, and 0–7 cm / 7–28 cm soil moisture (30m cache). |
| **Maharashtra APMC Mandi** | `backend/live_mandi.py` | https://vegetablemarketprice.com/api/dataapi/market/maharashtra/today | Live Maharashtra wholesale vegetable rates + CACP MSP baselines ([agmarknet.gov.in](https://agmarknet.gov.in/)). |
| **MahaDBT Portal** | `backend/subsidy_engine.py` | https://mahadbt.maharashtra.gov.in/ | Official Maharashtra subsidy rules (*Magel Tyala Shet Tale*, *Bhausaheb Fundkar*, *PMKSY*). |

---

## ⚙️ How It Works & Processing Pipeline

```mermaid
flowchart LR
    A[GIS Thematic Layers<br/>Admin, GW Prospect, Recharge Priority,<br/>Structures, Drainage, Lineaments] --> D[Spatial Pipeline<br/>EPSG:32643 join & 1km² grid]
    B[Historical Rainfall NASA POWER<br/>& Live NOAA ONI] --> D
    D --> E[Feature Engineering<br/>9 GIS + rainfall + ENSO flags]
    E --> F[XGBoost Classifier<br/>+ SHAP TreeExplainer]
    F --> G[Live FastAPI Engines<br/>Hydrology Q=CIA, Crops,<br/>Economics, Subsidies]
    G --> H[Konkan Krishi AI Dashboard<br/>Leaflet.js + Bilingual Dossier]
```

1. **Spatial & Hydrogeological Lookup (`backend/soil_engine.py`):**
   - Queries `admin_boundary.geojson`, `groundwater_prospect.geojson`, `recharge_priority.geojson`, and `recharge_structure.geojson` in `EPSG:4326` using Shapely point-in-polygon checks.
   - Maps the location to Konkan soil profiles (*Deep Red Laterite / Jambha*, *Medium Black / Riverine Clay Loam*, or *Coastal Retad / Kharland*).
2. **ML Inference & Explainability (`backend/ml_engine.py`):**
   - Loads the trained `XGBClassifier` (`outputs/backend/gis_rainfall_elnino/model.joblib`).
   - Extracts GIS features from the nearest `spatial_dataset.geojson` cell or computes live `EPSG:32643` UTM distances/densities to lineaments and drainage streams, combines them with district rainfall and ENSO state, and returns the predicted recharge class, confidence %, and top SHAP drivers.
3. **Parametric Hydrology & Structure Sizing (`backend/water_engine.py`):**
   - Converts Acres + Gunthas (`1 Acre = 40 Gunthas = 4,046.86 m²`) and computes harvestable farm runoff via the Rational Method ($Q = C \times I \times A$) adjusted for El Niño / simulated drought deficits.
   - Sizes a trapezoidal **500-micron UV geomembrane Farm Pond** (`1:1.5` side slope), **Jalkund**, **Continuous Contour Trenches (CCT)**, and a **Well Recharge Filter Chamber** (or New Dug-Well if rainfed).
4. **Agronomy, Economics & Subsidies (`crop_engine.py`, `economics_engine.py`, `subsidy_engine.py`):**
   - Adjusts crop recommendations and yields for ENSO severity, multiplies by live APMC / MSP rates, computes drought-risk margin and pond payback years, and matches MahaDBT subsidies.

---

## 📈 Model Evaluation Results

Evaluation on 300 held-out samples and 4-fold Leave-One-Group-Out spatial cross-validation (1,500 labeled samples):

| Experiment | Features | Accuracy ↑ | Weighted F1 ↑ | Spatial CV F1 (Mean) ↑ |
|------------|----------|:----------:|:-------------:|:----------------------:|
| `gis_only` | 9 GIS features | 0.890 | 0.883 | 0.855 |
| `gis_rainfall` | 9 GIS + annual rainfall | 0.890 | 0.883 | **0.859** |
| **`gis_rainfall_elnino`** | **9 GIS + rainfall + El Niño** | **0.893** | **0.886** | **0.859** |

<sub>Source: [05_Code/outputs/backend/experiments.json](05_Code/outputs/backend/experiments.json).</sub>

---

## 🚀 Getting Started & Commands

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/VinayakSaindane/Al-Driven-Aquifer-Recharge.git
cd Al-Driven-Aquifer-Recharge/05_Code
pip install -r requirements.txt
```

### 2. Start the FastAPI Backend & Interactive Dashboard
```bash
cd 05_Code
python3 -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```
- **Web Dashboard:** http://127.0.0.1:8000/
- **Interactive Swagger API Docs:** http://127.0.0.1:8000/docs

### 3. Run the Automated Test Suite
```bash
cd 05_Code
python3 -m pytest tests/test_konkan_farmer_api.py -v
```

### 4. (Optional) Refresh Climate Data or Re-run ML Pipeline
```bash
cd 05_Code
# Download latest NASA POWER rainfall & NOAA ONI into data/rainfall.csv
python3 -m backend.ingest_climate

# Rebuild spatial dataset & retrain XGBoost models (requires full thematic GeoJSONs)
python3 -m backend.pipeline
```

---

## 🔌 API Endpoints & Routing

| Method | Route | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the interactive Leaflet.js farmer dashboard (`website/index.html`). |
| `GET` | `/api/health` | Service health check and Konkan scope metadata. |
| `GET` | `/api/konkan/talukas` | Lists all 46 Konkan Talukas grouped across the 5 districts with coordinates. |
| `GET` | `/api/live/enso` | Live NOAA CPC Oceanic Niño Index (ONI) and Konkan monsoon impact. |
| `GET` | `/api/live/weather?lat=...&lon=...` | Live Open-Meteo current weather, 7-day forecast, $ET_0$, and soil moisture. |
| `GET` | `/api/live/mandi` | Live Maharashtra APMC wholesale rates & CACP MSP floors. |
| `POST` | `/api/farmer/diagnose` | Master pipeline: GIS + XGBoost/SHAP + ENSO + Weather + Water + Crops + Economics + Subsidies (supports `climate_scenario`: `live`, `normal`, `elnino`, `severe`). |
| `POST` | `/api/farmer/scenario-simulate` | Interactive El Niño rainfall-deficit stress simulator. |
| `POST` | `/api/farmer/export-dossier` | Generates a printable bilingual (`en` / `mr`) HTML farmer advisory dossier. |
| `GET` | `/api/recharge/map` | Returns Konkan spatial recharge dataset in GeoJSON format. |

---

## 🗂️ Repository Structure

```
Al-Driven-Aquifer-Recharge/
├── 01_One_Page_Document/     One-page project summary (PDF & DOCX)
├── 02_Logbook/               Scanned PBL logbook (PDF)
├── 03_Report/                Full project report (PDF & DOCX)
├── 04_PPT/                   Final presentation (PPTX & PDF)
├── 05_Code/                  Source code, GIS datasets, website, tests
│   ├── assets/               Somaiya Institute logos
│   ├── backend/              FastAPI app, ML/GIS/water/crop/economics/subsidy engines
│   ├── data/                 Konkan GeoJSON layers, rainfall CSV, climate provenance
│   ├── multi_district_recharge_website/
│   │   └── website/          Interactive Leaflet.js frontend dashboard
│   ├── outputs/backend/      Experiment metrics, spatial dataset & trained .joblib models
│   ├── tests/                Automated FastAPI & engine test suite (pytest)
│   ├── requirements.txt      Python dependencies
│   └── README.md             Detailed platform documentation
├── 06_Research_Paper/        IEEE-format research paper (PDF & DOCX)
├── 07_Poster/                Project poster (PDF & DOCX)
├── docs/                     Methodology, blueprint, production notes & screenshots
├── .github/workflows/        Automated pytest checks on push/PR (GitHub Actions)
├── CITATION.cff              Citation metadata
├── LICENSE                   MIT licence
└── README.md
```

---

## 🛠️ Tech Stack

| Category | Tools |
|----------|-------|
| Language | Python 3.13 |
| Geospatial | GeoPandas, Shapely, PyProj, Leaflet.js |
| Machine Learning | XGBoost, scikit-learn, SHAP, joblib |
| Data Processing | pandas, NumPy |
| Backend API | FastAPI, Uvicorn, Pydantic |
| Live Data | NOAA CPC ONI, Open-Meteo, Maharashtra APMC, NASA POWER |
| Testing & CI | pytest, GitHub Actions |

---

## ⚠️ Limitations

- Recharge potential zones, seasonal water-table depths, and hydraulic structure sizes are **decision-support estimates** (not live well piezometer readings) and require local hydrogeological verification prior to construction.
- Cost and cultivation baselines reflect standard Maharashtra DSR / Agri Cost Committee figures; live weather, ENSO, and APMC endpoints rely on external public APIs with built-in fallback baselines when offline.

---

## 📖 Citation

If you use this work, please cite it. GitHub also shows a **Cite this repository** button from [CITATION.cff](CITATION.cff).

```bibtex
@software{konkan_krishi_ai_2026,
  author  = {Gudhka, Drashti and Saindane, Vinayak and Patel, Meet},
  title   = {Konkan Krishi AI: AI-Driven Aquifer Recharge Potential Mapping Using GIS and Historical El Ni{\~n}o Rainfall Data via XGBoost},
  year    = {2026},
  version = {2.0.0},
  url     = {https://github.com/VinayakSaindane/Al-Driven-Aquifer-Recharge}
}
```

---

## 📜 License

This project is released under the [MIT License](LICENSE).

---

## 🙏 Acknowledgements

We thank our Principal **Dr. Vivek Sunnapwar**, our Head of Department **Dr. Milind Nemade**, and our Project Guide **Dr. Vaishali Wadhe** for their continuous guidance and support. We also thank **MRSAC**, **CGWB**, **GSDA**, **SOI**, **GSI**, **NASA POWER**, **NOAA Climate Prediction Center**, and **Open-Meteo** for geospatial and climate data.

---

<div align="center">

**K J Somaiya Institute of Technology** · An Autonomous Institute Permanently Affiliated to University of Mumbai

⭐ *If you find this project useful, consider giving it a star!*

</div>
