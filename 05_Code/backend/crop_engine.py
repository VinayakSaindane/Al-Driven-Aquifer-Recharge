"""Live Agronomic and Crop Intelligence Engine for Konkan Agriculture.
Generates tailored crop portfolios, dynamic yield modeling under ENSO stress, and climate calendars.
"""

from __future__ import annotations
from typing import Any, Dict, List


def recommend_crops(
    acres: float,
    gunthas: float,
    soil_profile: Dict[str, Any],
    enso_data: Dict[str, Any],
    season: str = "kharif",
    water_source: str = "rainfed",
    farming_goal: str = "max_profit"
) -> Dict[str, Any]:
    """Recommend best-fit crop portfolios for the farmer's exact soil, landholding, and live ENSO risk."""
    total_acres = round(acres + (gunthas / 40.0), 2)
    soil_code = soil_profile.get("soil_code", "laterite_jambha")
    oni_anomaly = enso_data.get("oni_anomaly", 0.0)
    is_el_nino = oni_anomaly >= 0.5
    severity = enso_data.get("severity_score", 0.2)

    # 1. Determine optimal crop portfolios across 3 seasons + perennial
    kharif_crops = _get_kharif_crops(soil_code, is_el_nino, severity)
    rabi_crops = _get_rabi_crops(soil_code, water_source, is_el_nino, severity)
    horticulture_crops = _get_horticulture_crops(soil_code, is_el_nino, severity)

    # 2. Compute dynamic yields scaled to farmer's acreage
    for crop in kharif_crops + rabi_crops + horticulture_crops:
        crop["total_farm_expected_yield_normal"] = round(crop["yield_per_acre_normal"] * total_acres, 1)
        crop["total_farm_expected_yield_elnino"] = round(crop["yield_per_acre_elnino"] * total_acres, 1)

    # 3. Dynamic season action calendar
    calendar = _generate_calendar(season, is_el_nino, enso_data.get("impact_konkan", {}))

    return {
        "status": "success",
        "farmer_context": {
            "total_acres": total_acres,
            "soil_type": soil_profile.get("name_en"),
            "water_source": water_source,
            "season": season,
            "enso_active_mode": enso_data.get("category")
        },
        "climate_resilience_summary": {
            "is_el_nino_stress": is_el_nino,
            "yield_loss_risk_without_adaptation": f"{int(severity * 35)}% to {int(severity * 50)}%",
            "recommended_strategy": (
                "Adopt short-duration drought-hardy varieties (Karjat-184 / Dapoli-1), schedule protective pond irrigation during tillering, and apply foliar anti-stress potassium sprays."
                if is_el_nino else
                "Optimal conditions. Maximize yield with high-value varieties (Wada Kolam / Alphonso Mango) and balanced NPK nutrition."
            )
        },
        "recommendations": {
            "kharif_monsoon": kharif_crops,
            "rabi_post_monsoon": rabi_crops,
            "perennial_horticulture": horticulture_crops
        },
        "calendar_advisory": calendar
    }


def _get_kharif_crops(soil: str, is_el_nino: bool, severity: float) -> List[Dict[str, Any]]:
    crops = []

    # Paddy / Rice
    if soil in ["clay_loam_kali", "laterite_jambha"]:
        if is_el_nino:
            crops.append({
                "crop_id": "paddy_karjat",
                "name_en": "Drought-Resilient Rice (Karjat-184 / Ratnagiri-1)",
                "name_mr": "दुष्काळ-सहनशील भात (कर्जत-१८४ / रत्नागिरी-१)",
                "commodity_key": "paddy_karjat",
                "duration_days": "100 - 110 days (Short Duration)",
                "water_need_mm": 950,
                "yield_per_acre_normal": 22.0,  # quintals
                "yield_per_acre_elnino": round(22.0 * (1.0 - (severity * 0.18)), 1),
                "yield_unit": "quintal",
                "sowing_window": "June 15 - June 28 (Direct Seeded Rice or Mat Nursery)",
                "elnino_advantage": "Matures 25 days earlier than traditional varieties, escaping late monsoon cutoff and terminal water stress.",
                "crisis_spray": "Foliar spray of 1% Potassium Chloride (KCl) during 10+ day dry spells to reduce transpiration."
            })
        else:
            crops.append({
                "crop_id": "paddy_wada_kolam",
                "name_en": "Premium Aromatic Rice (Wada Kolam / Karjat-3)",
                "name_mr": "सुवासिक वाडा कोलम / कर्जत-३ भात",
                "commodity_key": "paddy_wada_kolam",
                "duration_days": "130 - 140 days",
                "water_need_mm": 1300,
                "yield_per_acre_normal": 24.0,
                "yield_per_acre_elnino": round(24.0 * (1.0 - (severity * 0.32)), 1),
                "yield_unit": "quintal",
                "sowing_window": "June 05 - June 20",
                "elnino_advantage": "Premium market price at APMC Vashi; requires farm pond backup during dry breaks.",
                "crisis_spray": "Supplemental 50mm flood irrigation from farm pond at panicle initiation stage."
            })

    # Finger Millet / Nachani (Ragi) - Ideal for hilly Laterite
    crops.append({
        "crop_id": "finger_millet_nachani",
        "name_en": "Finger Millet / Nachani (Dapoli-1 / Dapoli-2)",
        "name_mr": "नाचणी / रागी (दापोली-१)",
        "commodity_key": "finger_millet_nachani",
        "duration_days": "110 - 120 days",
        "water_need_mm": 420,
        "yield_per_acre_normal": 11.5,
        "yield_per_acre_elnino": round(11.5 * (1.0 - (severity * 0.08)), 1), # Minimal loss!
        "yield_unit": "quintal",
        "sowing_window": "June 20 - July 05",
        "elnino_advantage": "Ultra-hardy C4 photosynthetic crop. Thrives on acidic laterite slopes with minimal water; guaranteed MSP safety floor.",
        "crisis_spray": "Intercrop with pigeon pea (Tur) in 4:2 ratio for risk diversification."
    })

    return crops


def _get_rabi_crops(soil: str, water_source: str, is_el_nino: bool, severity: float) -> List[Dict[str, Any]]:
    crops = []

    # Konkan Wal - Relay cropping using residual moisture
    crops.append({
        "crop_id": "konkan_wal",
        "name_en": "Konkan Wal / Field Bean (Relay Crop / जोडपीक)",
        "name_mr": "कोकण वाल (उभे भातात पेरणी)",
        "commodity_key": "konkan_wal",
        "duration_days": "110 - 125 days",
        "water_need_mm": 280,
        "yield_per_acre_normal": 6.0,
        "yield_per_acre_elnino": round(6.0 * (1.0 - (severity * 0.25)), 1),
        "yield_unit": "quintal",
        "sowing_window": "October 20 - November 10 (Sown 7-10 days before paddy harvest in moist soil)",
        "elnino_advantage": "Zero-tillage crop requiring NO irrigation pumps. Fixes 60 kg atmospheric nitrogen/acre, enriching soil for next year.",
        "crisis_spray": "Apply paddy straw mulching immediately after harvest to seal soil capillary moisture."
    })

    # Kulith / Horsegram
    crops.append({
        "crop_id": "kulith_horsegram",
        "name_en": "Kulith / Horsegram (Dapoli-1)",
        "name_mr": "कुळीथ (हुलगा)",
        "commodity_key": "kulith_horsegram",
        "duration_days": "90 - 100 days",
        "water_need_mm": 220,
        "yield_per_acre_normal": 5.2,
        "yield_per_acre_elnino": round(5.2 * (1.0 - (severity * 0.12)), 1),
        "yield_unit": "quintal",
        "sowing_window": "November 01 - November 20",
        "elnino_advantage": "Deep taproot system accesses sub-surface moisture; extremely low cost of cultivation (₹6,000/acre).",
        "crisis_spray": "Single life-saving foliar spray of 2% urea at pre-flowering stage."
    })

    # Watermelon or Sweet Corn if farmer has well/farm pond
    if water_source in ["open_well", "borewell", "farm_pond", "river_lift"]:
        crops.append({
            "crop_id": "watermelon",
            "name_en": "Watermelon (Sugar Baby / Maxx Hybrid)",
            "name_mr": "कलिंगड (हायब्रीड)",
            "commodity_key": "watermelon",
            "duration_days": "85 - 90 days",
            "water_need_mm": 450,
            "yield_per_acre_normal": 140.0,
            "yield_per_acre_elnino": round(140.0 * (1.0 - (severity * 0.10)), 1),
            "yield_unit": "quintal",
            "sowing_window": "December 15 - January 15",
            "elnino_advantage": "High cash turnover in 90 days. Uses silver-black plastic mulch and drip lines from farm pond to reduce water consumption by 50%.",
            "crisis_spray": "Operate drip irrigation early morning (6 AM - 8 AM) to avoid evaporative loss."
        })

    return crops


def _get_horticulture_crops(soil: str, is_el_nino: bool, severity: float) -> List[Dict[str, Any]]:
    crops = []

    # Alphonso Mango (Hapus) - Konkan King
    crops.append({
        "crop_id": "alphonso_mango",
        "name_en": "Alphonso Mango / Hapus (GI Ratnagiri / Devgad)",
        "name_mr": "हापूस आंबा (भौगोलिक मानांकन)",
        "commodity_key": "alphonso_mango",
        "duration_days": "Perennial (Harvest March - May)",
        "water_need_mm": 700,
        "yield_per_acre_normal": 320.0,  # boxes of 4 dozen
        "yield_per_acre_elnino": round(320.0 * (1.0 - (severity * 0.38)), 1),
        "yield_unit": "box_of_4_dozen",
        "sowing_window": "Plantation: July - August | Flowering Care: October - January",
        "elnino_advantage": "Premium export commodity (₹2,500 - ₹4,500/box). High density 5m × 5m planting supported by Bhausaheb Fundkar 100% subsidy.",
        "crisis_spray": "Apply Paclobutrazol (Cultar) in late August. Spray 1% Potassium Nitrate (KNO3) in November to stimulate uniform flowering during warm winter spells."
    })

    # Cashew (Kaju)
    crops.append({
        "crop_id": "cashew_raw_nuts",
        "name_en": "Cashew / Kaju (Vengurla-4 / Vengurla-7)",
        "name_mr": "काजू (वेंगुर्ला-४ / वेंगुर्ला-७)",
        "commodity_key": "cashew_raw_nuts",
        "duration_days": "Perennial (Harvest February - April)",
        "water_need_mm": 500,
        "yield_per_acre_normal": 8.0,  # quintals raw nuts
        "yield_per_acre_elnino": round(8.0 * (1.0 - (severity * 0.15)), 1),
        "yield_unit": "quintal",
        "sowing_window": "Plantation: July - August | Pruning & Spray: October",
        "elnino_advantage": "Tolerates stony laterite wastelands and summer moisture stress. High continuous demand from Konkan cashew processing mills.",
        "crisis_spray": "Spray Lambda-cyhalothrin (0.6ml/L) to prevent Tea Mosquito Bug during flushing and panicle emergence."
    })

    return crops


def _generate_calendar(season: str, is_el_nino: bool, impact: dict) -> List[Dict[str, Any]]:
    delay = impact.get("monsoon_delay_days", 0)
    return [
        {
            "phase": "Phase 1: Soil Prep & Nursery (मे अखेर - जून)",
            "timing": f"June {10 + delay} - June {25 + delay}",
            "activity": "Nursery bed preparation with Trichoderma viride seed treatment. Ploughing along contour lines.",
            "elnino_caution": f"Monsoon onset projected to be delayed by ~{delay} days. Stagger nursery sowing into two batches (15-day gap) to hedge against delayed monsoon showers."
        },
        {
            "phase": "Phase 2: Transplanting & Tillering (जुलै)",
            "timing": "July 01 - July 25",
            "activity": "Transplanting 21-25 day old seedlings. Apply 50% basal Nitrogen and 100% Phosphorus and Potash.",
            "elnino_caution": "If dry spell occurs after transplanting, do not allow mud to crack. Activate emergency farm pond siphon for 2-inch standing water."
        },
        {
            "phase": "Phase 3: Panicle Initiation & Water Harvesting (ऑगस्ट)",
            "timing": "August 01 - August 25",
            "activity": "Top dressing with remaining Nitrogen. Monitor farm pond water levels and clear silt trap inlet.",
            "elnino_caution": "Apply 1% Potassium Nitrate foliar spray on orchards (Mango/Cashew) to build drought tolerance."
        },
        {
            "phase": "Phase 4: Harvest & Rabi Relay Sowing (सप्टेंबर - ऑक्टोबर)",
            "timing": "September 25 - October 20",
            "activity": "Drain paddy fields 10 days before harvest. Broadcast Konkan Wal / Kulith seeds in standing crop (Paira cropping) before rice cut.",
            "elnino_caution": "Early monsoon withdrawal risk is high. Relay sow pulses immediately to capture residual root-zone moisture before topsoil bakes."
        }
    ]

