# Konkan Krishi AI (कोकण कृषी AI)
## End-to-End Climate-Resilient Agricultural & Water Intelligence Platform for Konkan Farmers
### 100% Dynamic Architecture Powered by Live APIs & Real-Time Geospatial Computation

---

## 1. Executive Summary & Strategic Realignment

### 1.1 The Problem We Are Solving
The previous version of AquaMap AI covered multiple disparate districts (Thane, Palghar, Raigarh, Nashik) and attempted to serve four distinct personas: urban builders, industrial developers, government planners, and farmers. This multi-target approach resulted in a scattered product experience.

Furthermore, static or pre-computed grids do not reflect the day-to-day realities of farmers:
- Weather conditions change daily.
- El Niño/La Niña sea surface temperatures evolve monthly.
- Mandi prices at APMC markets fluctuate daily based on arrivals.
- Farm boundaries and acreage differ for every single farmer.

### 1.2 The Absolute Mandate: 100% Dynamic, Zero Static Mockups
**Every single metric, prediction, sizing, and pricing calculation is executed on-the-fly through live data feeds and APIs:**
1. **Live Climate & El Niño Feed:** Live NOAA CPC Oceanic Niño Index (ONI) + live Open-Meteo & NASA POWER weather, 7-day precipitation forecasts, and root-zone soil moisture ($0-7\text{ cm}$, $7-28\text{ cm}$, $28-100\text{ cm}$).
2. **Live Geospatial & Soil Queries:** Real-time spatial point-in-polygon queries against authoritative NBSS&LUP soil vectors, SRTM/CartoDEM slope, GSI lithology, CGWB aquifer prospects, and SOI drainage lines for any exact coordinates clicked on the map.
3. **Live Parametric Hydraulic Sizing:** Dynamic runoff calculations ($Q = C \times I \times A$) and exact physical sizing of Farm Ponds (*Shet Tale*) and *Jalkunds* based on the farmer's live acreage input.
4. **Live APMC Mandi Price Intelligence:** Real-time daily wholesale prices for Maharashtra agricultural and horticultural commodities, coupled with official Government Minimum Support Prices (MSP).
5. **Live Financial & Risk Engine:** Dynamic calculation of cultivation costs, projected yield under live ENSO stress, gross revenue, net profit, and risk tolerance margins.
6. **Live Maharashtra Subsidy Matcher:** Algorithmic evaluation of landholding and asset criteria for *Magel Tyala Shet Tale*, *Bhausaheb Fundkar Scheme*, and *PMKSY*.
7. **Bilingual Dynamic Dossier:** Live-generated farm advisory and printable PDF report card in English and Marathi.

---

## 2. Geographical & Agro-Climatic Profile of Konkan

### 2.1 The Konkan Hydrogeological Paradox
The Konkan region is a narrow strip bounded by the Sahyadri mountains (Western Ghats) to the east and the Arabian Sea to the west:
- **Precipitation:** Konkan receives between **2,500 mm and 4,200 mm of annual rainfall**, making it one of the wettest zones in India.
- **The Paradox:** Despite immense rainfall, almost 85% of it flows into the Arabian Sea within hours due to steep slopes and short, fast-flowing rivers. By February–March, rivers dry up, water tables drop steeply in shallow lateritic and basaltic aquifers, and farmers face severe water shortages during the critical summer and Rabi seasons.

```
 Western Ghats (Sahyadri)               Undulating Foothills             Coastal Littoral
 (Steep Basalt Ridges)                (Laterite Plateaus / Varkas)        (Alluvial Valleys & Creeks)
       ▲                                       ▲                                    ▲
       │                                       │                                    │
 [High Runoff]                        [Rapid Leaching & Runoff]            [Salinity Ingress Risk]
  3,500 - 4,200 mm                     Forests, Mango, Cashew               Paddy, Coconut, Betel
```

### 2.2 Coverage Districts and Talukas (46 Talukas Total)
| District | Taluka Count | Key Talukas | Agro-Ecological Characteristics |
| :--- | :--- | :--- | :--- |
| **Palghar** | 7 | Palghar, Dahanu, Talasari, Jawhar, Mokhada, Wada, Vikramgad | Tribal rainfed belt, Wada Kolam rice, Chikoo, millets, undulating basaltic foothills. |
| **Thane** | 10 | Thane, Kalyan, Murbad, Shahapur, Bhiwandi, Ulhasnagar, Ambernath | River basins (Ulhas, Bhatsa), vegetable corridors supplying Mumbai/MMR, clay loams. |
| **Raigad** | 13 | Alibag, Pen, Panvel, Karjat, Mangaon, Mahad, Roha, Murud, Shrivardhan | Coastal alluvial, saline Kharland soils, Karjat rice research belt, arecanut, coconut. |
| **Ratnagiri** | 8 | Ratnagiri, Guhagar, Chiplun, Dapoli, Khed, Sangameshwar, Rajapur, Lanja | Heart of Alphonso (Hapus) mango, red laterite (Jambha) plateaus, cashew, Kulith, Wal. |
| **Sindhudurg** | 8 | Sawantwadi, Kudal, Vengurla, Malvan, Kankavli, Devgad, Vaibhavwadi, Dodamarg | High rainfall (>3,500mm), coastal laterite, Devgad Hapus, Cashew (Vengurla-4/7), spices. |

---

## 3. The Science of El Niño (ENSO) in Konkan Farming

### 3.1 How El Niño Disrupts Konkan Agriculture
El Niño (warming of sea surface temperatures in the central/eastern equatorial Pacific, measured by NOAA's ONI $\ge +0.5^\circ\text{C}$) directly affects the Indian Summer Monsoon (ISMR). In Konkan, it manifests in five distinct hazards:

```mermaid
flowchart TD
    ENSO[El Niño Anomaly / Positive ONI] --> A[Delayed Monsoon Onset]
    ENSO --> B[Prolonged Mid-Season Dry Spells]
    ENSO --> C[Premature Monsoon Withdrawal]
    ENSO --> D[Elevated Winter & Night Temperatures]
    ENSO --> E[Rapid Shallow Aquifer Depletion]

    A --> A1[Nursery drying, delayed paddy transplanting past optimum June window]
    B --> B1[Tillering arrest in paddy, moisture stress in young orchard saplings]
    C --> C1[Severe residual moisture deficit for Rabi pulses Wal, Kulith, Gram]
    D --> D1[Disrupted flowering in Alphonso Mango; vegetative flush instead of blossoms]
    E --> E1[Open dug wells dry up by January instead of April; summer irrigation failure]
```

### 3.2 Quantitative Impact Benchmark on Konkan Crops
| Crop | Normal Year Baseline | El Niño Impact Profile | Potential Yield Dip Without Intervention | Adaptive Strategic Intervention |
| :--- | :--- | :--- | :--- | :--- |
| **Kharif Rice (Paddy)** | 18–25 quintals/acre | 15–25 day dry spell during tillering; water stress at panicle emergence. | **-20% to -40%** | Switch to short-duration drought-tolerant varieties (Karjat-184, Sahyadri hybrid); direct seeded rice (DSR); emergency farm pond supplemental irrigation. |
| **Finger Millet (Nachani / Ragi)** | 8–12 quintals/acre | Highly resilient C4 plant, but seedling establishment suffers if onset is delayed. | **-5% to -15%** | Ideal hedge crop; intercropping with pigeon pea or pulses; Dapoli-1 variety. |
| **Alphonso Mango (Hapus)** | 2.5–3.5 tons/acre (or ~250–350 boxes) | Warm winter (night temp >18°C in Nov–Dec) suppresses flower buds; unseasonal rain induces anthracnose & blossom blight. | **-35% to -60%** | Regulated Paclobutrazol (Cultar) soil application; foliar potassium nitrate (1%) spray; micro-sprinklers for canopy cooling. |
| **Cashew (Kaju)** | 600–900 kg raw nuts/acre | High temperatures cause premature flower drop; tea mosquito bug flare-up. | **-15% to -30%** | Mulching base with organic waste; life-saving protective irrigation from Jalkund; Vengurla-4/7 varieties. |
| **Rabi Pulses (Wal / Kulith)** | 4–6 quintals/acre | Early monsoon retreat drains topsoil moisture before vegetative branching. | **-30% to -50%** | Zero-tillage relay sowing immediately after paddy harvest; straw mulching; foliar anti-transpirant sprays. |

---

## 4. End-to-End User Experience & System Architecture

### 4.1 Farmer's Journey Flow

```
┌────────────────────────────────────────────────────────────────────────┐
│                          1. FARMER INTAKE                              │
│  - Select Taluka / Village on Konkan Map or enter GPS Pin             │
│  - Landholding: Exact Acres & Gunthas (e.g. 2 Acres, 15 Gunthas)      │
│  - Current Water Assets: Rainfed / Dug Well / Borewell / Stream       │
│  - Farming Goal: High Profit / Water Security / Orchard Investment     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                   2. GEOSPATIAL & SOIL DIAGNOSTIC                      │
│  - Auto-retrieves: Soil Texture (Laterite/Clay/Alluvium), Depth, Slope │
│  - Hydrogeology: Aquifer type (Basalt/Laterite), Drainage, Lineament   │
│  - Infiltration Capacity (mm/hr) & Runoff Coefficient (C)              │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                   3. EL NIÑO / ENSO CLIMATE ENGINE                     │
│  - Live NOAA ONI Status & IMD Seasonal Forecast                        │
│  - Tailored Konkan Monsoon Anomaly: Normal / Moderate El Niño / Severe │
│  - Risk Matrix: Expected dry-spell duration & groundwater drop date    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│             4. PRECISION CROP & ROTATION RECOMMENDATIONS               │
│  - Kharif: Climate-resilient varieties with seed rates & nursery dates │
│  - Rabi: Moisture-adaptive pulses, vegetables, or relay crops          │
│  - Perennial: Mango, Cashew, Spices protective schedules               │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│           5. ON-FARM WATER BUDGETING & RECHARGE SIZING                 │
│  - Farm Runoff Calculation: Q = C × I × A (based on farmer's acreage)  │
│  - Sizing: Farm Pond (Shet Tale in m³), Jalkund, Contour Trenches      │
│  - Cost & Excavation Specs tailored to land size                       │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│              6. FINANCIALS, MANDI PRICES & PROFIT CALCULATOR           │
│  - Cultivation Cost vs Expected Gross Revenue per Acre                 │
│  - APMC Price Benchmarks (Vashi, Kalyan, Ratnagiri, Mangaon)           │
│  - Normal Year vs El Niño Stress Net Profit & Downside Risk            │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│              7. MAHARASHTRA GOVERNMENT SUBSIDY NAVIGATOR               │
│  - Auto-matches: Magel Tyala Shet Tale, Bhausaheb Fundkar, PMKSY       │
│  - Subsidy Amount (₹) + Out-of-pocket investment required              │
│  - Required documents (7/12, 8-A, Bank Passbook) & Direct Portal Link   │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                  8. ACTIONABLE DOSSIER / REPORT EXPORT                 │
│  - Dynamic Season Calendar (Week-by-week tasks)                        │
│  - Emergency El Niño Drought Action Plan                               │
│  - 1-Click Printable / PDF Farmer Advisory in English & Marathi        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Detailed Component Specifications

### 5.1 Component 1: Farm & Land Intake Engine
- **Geographic Input:** Click on the Konkan map, search by Taluka/Village, or input latitude/longitude.
- **Land Measurement:** Support both metric units and traditional Konkan units:
  - 1 Acre = 40 Gunthas = 4,046.86 $m^2$.
  - 1 Guntha = 101.17 $m^2$ (~33 ft × 33 ft).
  - Quick presets: 0.5 Acre (20 Gunthas - typical marginal paddy farmer), 1 Acre, 2.5 Acres, 5 Acres, 10 Acres (orchard).
- **Existing Water Infrastructure:**
  - Rainfed only (Jirayat / कोरडवाहू)
  - Open Dug Well (Vihir / विहीर) - diameter, depth, drying month
  - Borewell (कूपनलिका)
  - Farm Pond (Shet Tale / शेततळे)
  - Seasonal River / Nala Lift (नाला / ओढा)

### 5.2 Component 2: Geospatial & Soil Profiling Engine
- Powered by authoritative data already in `data/`:
  - `soil.geojson` (NBSS&LUP): Soil texture, depth, drainage class, erosion hazard.
  - `slope.geojson` (CartoDEM/SRTM): Slope percentage and runoff velocity.
  - `lithology.geojson` (GSI): Basalt flows vs Coastal Laterite cap.
  - `groundwater_prospect.geojson` (CGWB): Aquifer yield potential.
  - `drainage_soi.geojson`: Distance to natural stream and local drainage density.
- **Soil Intelligence Mapping for Konkan:**
  - *Jambha (Laterite Red Soil):* Highly porous, acidic (pH 5.2–6.2), low organic phosphorus, rich in iron/aluminum, ideal for mango, cashew, coconut.
  - *Kali / Gaal (Riverine Silt & Clay Loam):* High water-holding capacity, optimal for high-yielding paddy varieties and winter vegetables.
  - *Retad / Kharland (Coastal Sandy / Saline Alluvium):* Free draining, subject to tidal saline backwaters; requires salt-tolerant crops (Kharland paddy like Panvel-1, 2) or coastal coconut.

### 5.3 Component 3: The El Niño (ENSO) Climate Advisory Engine
- **Input Parameters:**
  - NOAA Oceanic Niño Index (ONI) for the target season ($+0.5$ to $+0.9$: Weak; $+1.0$ to $+1.4$: Moderate; $\ge +1.5$: Strong El Niño).
  - NASA POWER climatological precipitation baseline for the selected Konkan taluka.
- **Climate Stress Engine Computations:**
  1. **Monsoon Onset Shift:** Calculates expected delay (normal onset June 7–10 vs El Niño onset June 20–30).
  2. **Dry Spell Probability:** Predicts risk of extended breaks (>14 consecutive dry days in July or August).
  3. **Early Withdrawal Hazard:** Models rainfall cessation in early September vs normal October retreat.
  4. **Winter Temperature Anomaly:** Projects night temperature anomalies during flowering period (Nov–Jan) for horticultural crops.
  5. **Groundwater Receding Rate:** Calculates expected drop in local water table (typically drops 1.5 to 2.5 months earlier under El Niño conditions).

### 5.4 Component 4: Crop Decision Matrix & Yield Modeling
The system evaluates the landholding size, soil profile, and climate mode to generate personalized crop portfolios across three seasons:

```
Kharif (Monsoon)        Rabi (Post-Monsoon)        Perennial / Horticulture
────────────────         ───────────────────        ─────────────────────────
• Rice (Paddy)          • Konkan Wal (Bean)        • Alphonso Mango (Hapus)
• Finger Millet (Ragi)  • Kulith (Horsegram)       • Cashew (Kaju)
• Proso Millet (Varai)  • Cowpea (Chavali)         • Coconut & Arecanut
• Kharif Pulses         • Watermelon / Sweet Corn  • Spices (Nutmeg, Pepper)
```

#### Detailed Crop Profiles for Konkan:
1. **Paddy (Bhat / भात):**
   - *Normal Year Varieties:* Karjat-3, Wada Kolam, Ratnagiri-4, Sahyadri-4 (Duration: 125–140 days, high yield 22–28 quintals/acre).
   - *El Niño Adaptive Varieties:* Karjat-184, Ratnagiri-1, Sahyadri Hybrid, Panvel-1 (Duration: 100–115 days, drought-resistant, yield 16–22 quintals/acre).
2. **Finger Millet (Nachani / Ragi / नाचणी):**
   - Variety: Dapoli-1, Dapoli-2.
   - Water requirement: 350–450 mm (thrives on laterite hillsides / Varkas lands).
   - Yield: 9–14 quintals/acre. Excellent hedge against failed monsoon breaks.
3. **Konkan Wal (वाल) & Kulith (कुळीथ):**
   - Sown as relay crop (Uttera/Paira method) in standing paddy 7–10 days before harvest using residual moisture.
   - Water requirement: 250–300 mm. Requires zero external irrigation if sown on time.
   - Yield: 4–6 quintals/acre. High market demand in Mumbai/Pune markets.
4. **Alphonso Mango (हापूस आंबा):**
   - Spacing: 10m × 10m (traditional 40 trees/acre) or High Density 5m × 5m (160 trees/acre).
   - El Niño Protocol: Cultar application in August–September; micro-irrigation at pea-size fruit stage; potassium silicate and boron sprays.
5. **Cashew (काजू):**
   - Varieties: Vengurla-4, Vengurla-7, Vengurla-8.
   - Ideal for stony laterite wastelands and slopes; highly hardy during drought once established.

### 5.5 Component 5: On-Farm Water Budgeting & Hydraulic Sizing
Calculates volumetric runoff and sizes farm-scale water harvesting structures using the **Rational Method**:
$$Q = C \times I \times A$$
Where:
- $Q$ = Total monsoon runoff volume ($m^3$).
- $C$ = Runoff coefficient based on soil texture and slope (e.g., $0.35$ for permeable laterite, $0.60$ for clayey valley, $0.75$ for steep rocky slope).
- $I$ = Seasonal rainfall (mm), dynamically modified by El Niño scenario.
- $A$ = Farmer's land area ($m^2$) derived directly from user's acreage input.

#### Structures Sized to Landholding:
1. **Lined Farm Pond (*Shet Tale*):**
   - Standard Size 1 (for 1–2 acres): $20\text{m} \times 20\text{m} \times 3\text{m} \approx 1,000\text{ m}^3$ (10 lakh liters).
   - Standard Size 2 (for 3–5 acres): $30\text{m} \times 30\text{m} \times 3\text{m} \approx 2,400\text{ m}^3$ (24 lakh liters).
   - Plastic Lining: 500-micron multilayer UV-stabilized geomembrane to prevent laterite percolation loss.
   - Provides life-saving irrigation for 2–3 rounds during El Niño dry spells.
2. **Jalkund (जलकुंड - Micro-harvesting for Orchards):**
   - Low-cost $5\text{m} \times 5\text{m} \times 2\text{m}$ tank lined with 300-micron HDPE film (Capacity: 45,000 liters).
   - Cost: ₹8,000–₹12,000. Provides critical drip survival water for 100 mango or cashew grafts through summer.
3. **Continuous Contour Trenches (CCT) & Stone Bunds (दगडी बांध):**
   - For undulating Varkas slopes. Intercepts velocity, eliminates soil erosion, and recharges the down-slope shallow aquifer for valley wells.

### 5.6 Component 6: Financial Economics & Market Mandi Intelligence
Provides transparent farm financial projections:
- **Cost of Cultivation Breakdown:**
  - Land preparation & tillage (tractor/bullock)
  - Certified seeds / grafted saplings
  - Fertilizers (NPK, Urea, Vermicompost)
  - Plant protection & sprays (especially for Mango anthracnose / thrips)
  - Labor (transplanting, weeding, harvesting)
  - Micro-irrigation electricity/diesel
- **Yield & Price Benchmarking:**
  - Real Mandi price range from Konkan and MMR markets:
    - APMC Vashi (Navi Mumbai) — Primary terminal market
    - APMC Kalyan — Northern Konkan hub
    - APMC Ratnagiri & APMC Mangaon — Central & Southern Konkan hubs
  - Government Minimum Support Price (MSP) benchmarks for Paddy and Millets.
- **Scenario Stress Testing:**
  - **Normal Year:** Expected gross revenue, cost, and net profit.
  - **El Niño Stress Scenario:** Reduced yield projection, adjusted market price (often higher unit prices due to regional supply scarcity), and net profit impact.
  - **Payback & ROI:** Calculates return on investment for capital additions (e.g. farm pond or drip setup).

### 5.7 Component 7: Maharashtra Government Subsidy Navigator
Directly integrates Maharashtra State agricultural welfare schemes:
1. **Magel Tyala Shet Tale (मागेल त्याला शेततळे):**
   - ₹50,000 to ₹75,000 grant for farm pond excavation.
   - Additional ₹75,000 for 500-micron plastic lining under state soil conservation schemes.
   - Eligibility: 0.5 acre minimum holding.
2. **Bhausaheb Fundkar Fruit Plantation Scheme (भाऊसाहेब फुंडकर फळबाग लागवड योजना):**
   - 100% subsidy distributed across 3 years (Year 1: 50%, Year 2: 30%, Year 3: 20%) for mango, cashew, coconut, sapota, guava saplings, pitting, and planting.
   - Covers small/marginal farmers with 7/12 extract up to 10 hectares.
3. **Pradhan Mantri Krishi Sinchayee Yojana (PMKSY) - Per Drop More Crop:**
   - 55% subsidy for small/marginal farmers (and 45% for others) on drip irrigation systems and micro-sprinklers.
4. **PoCRA (Project on Climate Resilient Agriculture) / Mahadbt Portal:**
   - Subsidies for borewell recharge, shade nets, and micro-water harvesting.

### 5.8 Component 8: Dynamic Farming Advisory & Exportable Dossier
- Generates an actionable week-by-week calendar customized to the farmer's crop selection and local taluka monsoon onset date.
- **Crisis Trigger Warnings:**
  - *Dry spell > 7 days:* Advise protective 1-inch irrigation from farm pond; apply 2% potassium chloride (KCl) foliar spray to induce stomatal closure and reduce transpiration.
  - *Unseasonal December warmth:* Advise light evening sprinkler misting in mango orchards; apply 1% potassium nitrate ($KNO_3$) to stimulate panicle emergence.
- **Dossier Generation:**
  - Single-click generation of a cleanly formatted Farmer Advisory Dossier (viewable in browser or saved as PDF/Printable) in **English** and **Marathi (मराठी)**.

---

## 6. 100% Dynamic Technical Architecture & Live API Integration Plan

### 6.1 The Live External Data Ecosystem
Nothing in this platform is hardcoded or static. Every screen, calculator, and advisory is driven by live network APIs and real-time spatial calculations:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                LIVE EXTERNAL APIS & FEEDS                              │
├──────────────────────────┬─────────────────────────────┬───────────────────────────────┤
│ NOAA CPC ONI Service     │ Open-Meteo Agro Weather     │ Agmarknet / APMC Mandi Feeds  │
│ (Live ENSO / Pacific SST)│ (Live Weather, Soil Moisture│ (Daily Wholesale Prices & MSP │
│ oni.ascii.txt            │  0-7cm, 7-28cm, ET0)        │  Maharashtra APMCs)           │
└────────────┬─────────────┴──────────────┬──────────────┴───────────────┬───────────────┘
             │                            │                              │
             ▼                            ▼                              ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        FASTAPI BACKEND: DYNAMIC ENGINE PIPELINE                        │
│                                                                                        │
│  1. Live Climate Engine: Fetches real-time ONI & 7-day weather/soil moisture           │
│  2. Live Spatial Engine: Point-in-polygon queries on NBSS&LUP soil & CartoDEM slope   │
│  3. Live Hydrology Engine: Q = C × I × A sized dynamically to exact acreage & rainfall │
│  4. Live Crop & Yield Engine: Simulates yield loss & sowing dates based on live ONI    │
│  5. Live Economics Engine: Multiplies live APMC rates × dynamic yield × acreage        │
│  6. Live Subsidy Engine: Algorithmic matching with Maharashtra Govt schemes           │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        DYNAMIC FRONTEND DASHBOARD & DOSSIER                            │
│  - Live Map Click: Instantly queries coordinates for soil, elevation, and streams      │
│  - Live Sliders: Changes acreage or El Niño stress and sees financials update instantly│
│  - Live Weather Bar: Displays current local temp, humidity, and rainfall probability   │
│  - 1-Click Bilingual Dossier (English / Marathi) generated from live state             │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 6.2 Detailed Live Data Feed Specifications

| Domain | Live Source / API Endpoint | Refresh Rate | Extracted Data Fields | Function in System |
| :--- | :--- | :---: | :--- | :--- |
| **Live ENSO / El Niño** | **NOAA Climate Prediction Center (CPC)**<br>`https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt` | Monthly / Live Sync | Latest 3-month running mean SST anomaly (`ONI`), categorical state (`El Niño`, `Neutral`, `La Niña`). | Drives climate stress modifier on crop yields and groundwater drawdown rate. |
| **Live Local Weather & Soil Moisture** | **Open-Meteo Agricultural API**<br>`https://api.open-meteo.com/v1/forecast` | Real-time / Hourly | Current temp, relative humidity, wind speed, 7-day daily rainfall ($mm$), precipitation probability (%), reference evapotranspiration ($ET_0$), and soil moisture ($0-7\text{ cm}$, $7-28\text{ cm}$, $28-100\text{ cm}$). | Provides real-time micro-climate warnings, root-zone drought alerts, and emergency irrigation cues. |
| **Long-Term Climatology** | **NASA POWER Agroclimatology API**<br>`https://power.larc.nasa.gov/api/temporal/monthly/point` | Daily Cache / On-Demand | Monthly precipitation ($PRECTOTCORR$), solar insolation, temperature extremes (1981–present). | Computes 40-year baseline rainfall normals for each Konkan taluka to measure live anomalies. |
| **Live APMC Mandi Prices** | **Maharashtra Agricultural Marketing Board / Agmarknet Live Feeds**<br>`https://vegetablemarketprice.com/api/dataapi/market/maharashtra/today` & Data.gov.in Agmarknet API | Daily Live | Daily wholesale minimum, maximum, and modal price (₹/quintal and ₹/kg) for Rice, Mango, Cashew, Pulses, Vegetables across Vashi, Kalyan, Ratnagiri, Mangaon. | Drives dynamic revenue calculation: $\text{Gross Revenue} = \text{Acreage} \times \text{Yield} \times \text{Live Modal Price}$. |
| **Minimum Support Price (MSP)** | **Ministry of Agriculture & Farmers Welfare (CACP)** | Seasonal Official Bulletin | Official MSP floors for Paddy (Common & Grade A), Ragi/Finger Millet, Pulses. | Guarantees minimum safety price floor in downside risk analysis. |
| **Live Spatial Vector Intersections** | **On-the-fly Geospatial Processing (`backend/soil_engine.py`)** | Sub-second on map click | Spatial point-in-polygon on NBSS&LUP soil vectors, CartoDEM slope, GSI geology, and CGWB aquifer prospect. | Extracts exact soil texture, depth, drainage, slope, and distance to nearest drainage stream without static grid lookup. |

### 6.3 Dynamic REST Endpoints in FastAPI (`backend/api.py`)

1. `GET /api/live/enso`
   - Queries NOAA CPC live service; returns current ONI anomaly, anomaly trend, and El Niño intensity classification.
2. `GET /api/live/weather?lat={lat}&lon={lon}`
   - Queries Open-Meteo live API; returns current conditions, 7-day forecast, root-zone soil moisture, and evapotranspiration for that exact coordinate in Konkan.
3. `GET /api/live/mandi?commodity={crop}&market={market}`
   - Fetches live daily APMC wholesale prices and historical 30-day price trend for the selected crop.
4. `POST /api/farmer/diagnose`
   - Payload:
     ```json
     {
       "latitude": 18.52,
       "longitude": 73.18,
       "taluka": "Mangaon",
       "district": "Raigad",
       "acres": 2.5,
       "gunthas": 0,
       "soil_override": null,
       "water_source": "open_well",
       "farming_goal": "max_profit"
     }
     ```
   - **Dynamic Workflow:**
     - Executes live spatial intersection on NBSS&LUP soil and CartoDEM slope.
     - Fetches live weather and root-zone moisture for `(latitude, longitude)`.
     - Fetches live ONI status.
     - Runs Rational Method hydrology ($Q = C \times I \times A$) using live acreage and local slope/soil runoff coefficient.
     - Dynamically sizes Farm Pond (*Shet Tale*) dimensions (top width, bottom width, depth, liner $m^2$, cost) and Jalkund.
     - Computes crop suitability, dynamically adjusted yields for Normal vs El Niño, and fetches live APMC prices to project gross revenue and net profit.
     - Matches Maharashtra Government subsidies based on landholding category.
5. `POST /api/farmer/scenario-simulate`
   - Allows the farmer to move the El Niño stress slider (0% to +100% drought anomaly) and dynamically updates crop yield, water deficit, and financial returns in real time.
6. `POST /api/farmer/export-dossier`
   - Generates an HTML/PDF printable report dynamically populated with live data in English and Marathi.

---

## 7. Implementation Roadmap & Milestones

| Phase | Milestone | Deliverables | Status |
| :---: | :--- | :--- | :---: |
| **Phase 0** | **Architectural Blueprint & Alignment** | 100% Dynamic Live API Specification Document (This document). | **Complete (Ready for User Review)** |
| **Phase 1** | **Live Data Connectors & Konkan Scoping** | Ingestion modules for NOAA CPC live feed, Open-Meteo agro weather API, and Maharashtra APMC live price feeds; spatial boundary bounding to 5 Konkan districts. | *Pending "GO" Approval* |
| **Phase 2** | **Dynamic Computation Engines** | Implementation of `enso_engine.py`, `soil_engine.py` (point-in-polygon), `water_engine.py` (parametric sizing), `crop_engine.py` (yield dynamics), `economics_engine.py` (live mandi pricing), and `subsidy_engine.py`. | *Pending "GO" Approval* |
| **Phase 3** | **FastAPI Dynamic Endpoints** | Exposing the 6 live REST endpoints in `backend/api.py`, adding robust caching (TTLCache) for external APIs, and writing automated test suites. | *Pending "GO" Approval* |
| **Phase 4** | **Dynamic Farmer UI Dashboard** | Modern responsive interface with Leaflet/MapLibre map, live click-to-diagnose, real-time acreage sliders, live weather badges, dynamic financial charts, and Marathi language toggle. | *Pending "GO" Approval* |
| **Phase 5** | **Printable Dynamic Dossier & Live E2E Verification** | PDF/Printable report card generator, end-to-end browser and API testing across multiple real Konkan talukas. | *Pending "GO" Approval* |

---

## 8. Summary of What Changes

| Feature / Aspect | Previous State (AquaMap AI) | New State (Konkan Krishi AI) |
| :--- | :--- | :--- |
| **Geographic Scope** | Scattered across Thane, Palghar, Raigarh, and Nashik. | **Exclusively Konkan (5 Districts, 46 Talukas): Palghar, Thane, Raigad, Ratnagiri, Sindhudurg.** |
| **Target User** | Builders, Industrialists, Planners, Farmers. | **Exclusively Farmers (Marginal, Small, Medium, Orchardists).** |
| **Land Input** | Arbitrary 1 km² grid cells with no land size concept. | **Precise Landholding in Acres & Gunthas (e.g. 1.5 acres / 60 gunthas).** |
| **Soil Analysis** | Abstract GIS class names. | **Actionable agronomic soil profiles (Jambha laterite, river silt, coastal sand, acidity, water retention).** |
| **El Niño Modeling** | Generic scenario multiplier on ML model. | **End-to-end agronomic & hydrological impact on monsoon onset, dry spells, water tables, crop yields, and mango flowering.** |
| **Crops & Agronomy** | Placeholder generic crops. | **Authentic Konkan crops: Hapus Mango, Cashew, Wada Kolam & Karjat rice, Nachani, Konkan Wal, Kulith, Spices.** |
| **Water Harvesting** | Theoretical civil structures (Check Dam, Trench). | **On-farm practical structures sized to acreage: Lined Shet Tale, Jalkund, CCT, Bandhara.** |
| **Economics & Pricing**| None. | **End-to-end financial calculator: Cultivation cost, APMC Mandi prices (Vashi, Kalyan, Ratnagiri), net profit, and El Niño downside risk.** |
| **Govt Subsidies** | Simple text mentions. | **Dedicated Maharashtra scheme matcher (*Magel Tyala Shet Tale*, *Bhausaheb Fundkar*, *PMKSY*).** |
| **Language** | English only, technical jargon. | **Farmer-friendly language with bilingual English and Marathi (मराठी) support.** |
| **Output** | Screen-only map view. | **Interactive Dashboard + 1-Click Printable / Shareable Farmer Advisory Dossier.** |

