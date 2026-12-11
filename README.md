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

[📄 Report](03_Report/Konkan_Krishi_AI_Report.pdf) · [📝 Paper](06_Research_Paper/Konkan_Krishi_AI_IEEE_Paper.pdf) · [🖼️ Poster](07_Poster/Konkan_Krishi_AI_Poster.pdf) · [📊 Slides](04_PPT/Konkan_Krishi_AI_Presentation.pptx) · [🚀 Run it](#-getting-started)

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

- [Overview](#-overview)
- [Submission Documents](#-submission-documents)
- [Repository Structure](#-repository-structure)
- [Methodology](#-methodology)
- [Results](#-results)
- [Dashboard](#-dashboard)
- [Getting Started](#-getting-started)
- [Tech Stack](#-tech-stack)
- [Data Sources](#-data-sources)
- [Limitations](#-limitations)
- [Citation](#-citation)
- [License](#-license)
- [Acknowledgements](#-acknowledgements)

---

## 🔍 Overview

Groundwater is a critical freshwater source for agriculture in the **Konkan Agro-Climatic Zone** of Maharashtra (**Palghar, Thane, Raigad, Ratnagiri, and Sindhudurg** across all 46 Talukas). Identifying suitable zones for aquifer recharge requires analysing terrain, hydrogeology, land use, and monsoon variability together. **Konkan Krishi AI** combines multi-layer GIS data and historical El Niño (ENSO) rainfall records in an **XGBoost** classification pipeline, delivered through a live **FastAPI + Leaflet.js** farmer advisory platform.

**Highlights**

- ✅ **Multi-layer GIS + Climate ML pipeline:** integrates 9 spatial layers (soil, slope, lithology, geomorphology, LULC, lineament & drainage density/distances) with historical rainfall and El Niño indicators in `EPSG:32643`.
- ✅ **Live API-driven engines:** real-time **NOAA CPC ONI** (El Niño/La Niña) index, **Open-Meteo** 7-day weather & multi-depth soil moisture, and **Maharashtra APMC Mandi** market prices.
- ✅ **Hydraulic & water-harvesting sizing:** Rational Method runoff ($Q = C \times I \times A$), plastic-lined farm pond (*Shet Tale*) dimensions, Jalkunds, and Continuous Contour Trenches (CCT).
- ✅ **Crop, economics & subsidy advisor:** Kharif/Rabi/Horticulture recommendations, interactive El Niño stress simulator, Maharashtra scheme matching (*Magel Tyala Shet Tale*, *Bhausaheb Fundkar*, *PMKSY*), and bilingual (English / मराठी) printable dossiers.

---

## 📂 Submission Documents

| # | Document | File |
|:-:|----------|------|
| 1 | 📄 One Page Document | [PDF](01_One_Page_Document/Konkan_Krishi_AI_One_Page_Summary.pdf) · [DOCX](01_One_Page_Document/Konkan_Krishi_AI_One_Page_Summary.docx) |
| 2 | 📒 Logbook (scanned copy) | [PDF](02_Logbook/Konkan_Krishi_AI_Log_Book.pdf) |
| 3 | 📘 Project Report | [PDF](03_Report/Konkan_Krishi_AI_Report.pdf) · [DOCX](03_Report/Konkan_Krishi_AI_Report.docx) |
| 4 | 📊 Presentation (PPT) | [PPTX](04_PPT/Konkan_Krishi_AI_Presentation.pptx) · [PDF](04_PPT/Konkan_Krishi_AI_Presentation.pdf) |
| 5 | 💻 Code with Datasets | [05_Code/](05_Code/) |
| 6 | 📝 Research Paper (IEEE format) | [PDF](06_Research_Paper/Konkan_Krishi_AI_IEEE_Paper.pdf) · [DOCX](06_Research_Paper/Konkan_Krishi_AI_IEEE_Paper.docx) |
| 7 | 🖼️ Poster | [PDF](07_Poster/Konkan_Krishi_AI_Poster.pdf) · [DOCX](07_Poster/Konkan_Krishi_AI_Poster.docx) |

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
│   ├── backend/              FastAPI app, ML pipeline, soil/water/crop/economics/subsidy engines
│   ├── data/                 Konkan GeoJSON layers, rainfall CSV, climate provenance
│   ├── multi_district_recharge_website/
│   │   └── website/          Interactive Leaflet.js frontend dashboard
│   ├── outputs/backend/      Experiment metrics & spatial dataset (trained .joblib models gitignored)
│   ├── tests/                Automated FastAPI & engine test suite
│   ├── requirements.txt      Python dependencies
│   └── README.md             Detailed platform documentation
├── 06_Research_Paper/        IEEE-format research paper (PDF & DOCX)
├── 07_Poster/                Project poster (PDF & DOCX)
├── docs/                     Methodology, blueprint, production notes & dashboard screenshots
├── .github/workflows/        Automated pytest checks on push/PR (GitHub Actions)
├── CITATION.cff              Citation metadata
├── LICENSE                   MIT licence
└── README.md
```

---

## ⚙️ Methodology

```mermaid
flowchart LR
    A[GIS Thematic Layers<br/>Soil, Slope, Lithology, LULC,<br/>Drainage, Lineaments] --> D[Spatial Pipeline<br/>EPSG:32643 join & feature grid]
    B[Historical Rainfall<br/>& El Niño ONI] --> D
    D --> E[Feature Engineering<br/>9 GIS + rainfall + ENSO flags]
    E --> F[Train / Validation Split<br/>+ 4-Fold Spatial Validation]
    F --> G[XGBoost Classifier<br/>High / Moderate / Low]
    G --> H[Live FastAPI Engines<br/>NOAA ONI, Open-Meteo, APMC]
    H --> I[Konkan Krishi AI Dashboard<br/>Water, Crop, Economics & Subsidies]
```

| Step | Detail |
|------|--------|
| **Study area** | 5 Konkan districts (Palghar, Thane, Raigad, Ratnagiri, Sindhudurg), 46 Talukas |
| **Projection** | `EPSG:32643` (UTM Zone 43N) for spatial joins; `EPSG:4326` for web serving |
| **Samples** | 1,500 spatial samples (1,200 train / 300 validation + 4-fold spatial cross-validation) |
| **Target classes** | Aquifer recharge potential: `High`, `Moderate`, `Low` |
| **Model** | `XGBClassifier` (`gis_only`, `gis_rainfall`, `gis_rainfall_elnino` ablation variants) |

---

## 📈 Results

Evaluation on 300 held-out samples and 4-fold spatial validation (1,500 total samples):

| Experiment | Features | Accuracy ↑ | Weighted F1 ↑ | Spatial CV F1 (Mean) ↑ |
|------------|----------|:----------:|:-------------:|:----------------------:|
| `gis_only` | 9 GIS features | 0.890 | 0.883 | 0.855 |
| `gis_rainfall` | 9 GIS + annual rainfall | 0.890 | 0.883 | **0.859** |
| **`gis_rainfall_elnino`** | **9 GIS + rainfall + El Niño** | **0.893** | **0.886** | **0.859** |

<sub>Source: <a href="05_Code/outputs/backend/experiments.json">05_Code/outputs/backend/experiments.json</a>. Trained `.joblib` model artifacts are generated locally by `python -m backend.pipeline` and excluded from Git via `.gitignore`.</sub>

---

## 🖥️ Dashboard

The **Konkan Krishi AI** web platform is powered by **FastAPI** and **Leaflet.js**:

| Module | What it provides |
|--------|------------------|
| 🗺️ Spatial Diagnostics | Interactive 46-Taluka map, soil profile (*Jambha*, *Kali/Gaal*, *Retad/Kharland*), and recharge potential |
| 🌐 Live ENSO & Weather | Real-time NOAA CPC ONI status, Open-Meteo 7-day forecast, and multi-depth soil moisture |
| 💧 Hydraulic Sizing | Rational Method runoff, *Shet Tale* (farm pond) excavation & lining specs, Jalkunds, and CCTs |
| 🌱 Crop & Stress Simulator | Kharif/Rabi/Horticulture advisory with interactive El Niño rainfall deficit simulation |
| 💰 Economics & Subsidies | Live APMC Mandi prices, cost-benefit payback, and Maharashtra scheme eligibility + bilingual dossier |

<table>
<tr>
<td align="center"><img src="docs/screenshots/01_dashboard_overview.png" alt="Dashboard Overview"><br><b>Konkan Krishi AI Dashboard</b></td>
<td align="center"><img src="docs/screenshots/02_full_console.png" alt="Full Advisory Console"><br><b>Diagnostic &amp; Advisory Console</b></td>
</tr>
</table>

---

## 🚀 Getting Started

```bash
# 1. Clone the repository
git clone https://github.com/VinayakSaindane/Al-Driven-Aquifer-Recharge.git
cd Al-Driven-Aquifer-Recharge/05_Code

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Train / regenerate local XGBoost models
python -m backend.pipeline

# 4. Start the FastAPI backend & dashboard
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/** in your browser (interactive API docs at **http://127.0.0.1:8000/docs**).

**Run automated tests:**

```bash
cd 05_Code
python -m pytest tests/test_konkan_farmer_api.py -v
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
| Live Data | NOAA CPC ONI, Open-Meteo, Maharashtra APMC |
| Testing & CI | pytest, GitHub Actions |

---

## 📊 Data Sources

| Dataset | Description |
|---------|-------------|
| GIS Thematic Layers | Soil, slope, lithology, geomorphology, LULC, drainage, lineaments, groundwater prospects (MRSAC / CGWB / SOI) |
| Climate & Rainfall | Historical Konkan district rainfall & El Niño provenance ([climate_provenance.json](05_Code/data/climate_provenance.json)) |
| Live ENSO & Weather | NOAA Climate Prediction Center ONI & Open-Meteo Agro API |
| Market Prices | Maharashtra APMC wholesale modal prices & MSP baselines |

Additional methodology and dataset documentation: [docs/DATASETS_AND_METHODOLOGY.md](docs/DATASETS_AND_METHODOLOGY.md).

---

## ⚠️ Limitations

- Recharge potential zones and hydraulic structure sizes are **decision-support estimates** and require local field/hydrogeological verification prior to construction.
- Live weather, ENSO, and APMC endpoints rely on external public APIs (with built-in fallback baselines when offline).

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

We thank our Principal **Dr. Vivek Sunnapwar**, our Head of Department **Dr. Milind Nemade**, and our Project Guide **Dr. Vaishali Wadhe** for their continuous guidance and support. We also thank **MRSAC**, **CGWB**, **NOAA Climate Prediction Center**, and **Open-Meteo** for geospatial and climate data.

---

<div align="center">

**K J Somaiya Institute of Technology** · An Autonomous Institute Permanently Affiliated to University of Mumbai

⭐ *If you find this project useful, consider giving it a star!*

</div>
