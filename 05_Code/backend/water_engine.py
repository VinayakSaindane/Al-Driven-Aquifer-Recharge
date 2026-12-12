"""Live Parametric Hydrology & Farm-Scale Water Harvesting Sizing Engine.
Uses the Rational Method (Q = C × I × A) to calculate farm runoff and size Farm Ponds (Shet Tale) and Jalkunds.
"""

from __future__ import annotations
import math
from typing import Any, Dict


def calculate_water_budget(
    acres: float,
    gunthas: float,
    soil_profile: Dict[str, Any],
    annual_rainfall_mm: float = 3000.0,
    rainfall_deficit_pct: float = 0.0,
    existing_water_source: str = "rainfed"
) -> Dict[str, Any]:
    """Calculate farm runoff, water requirements, and size on-farm harvesting structures."""
    # Convert traditional Konkan units to square meters
    total_gunthas = round((acres * 40.0) + gunthas, 1)
    total_area_sqm = total_gunthas * 101.17
    total_area_acres = round(total_gunthas / 40.0, 2)

    # Effective rainfall adjusted for El Niño / ENSO anomaly
    effective_rainfall_mm = max(1200.0, annual_rainfall_mm * (1.0 - (rainfall_deficit_pct / 100.0)))
    effective_rainfall_m = effective_rainfall_mm / 1000.0

    # Runoff coefficient C from soil profile
    c_factor = soil_profile.get("runoff_coefficient", 0.40)

    # Rational Method: Q = C * I * A
    total_farm_runoff_m3 = round(c_factor * effective_rainfall_m * total_area_sqm, 1)
    total_farm_runoff_lakh_liters = round(total_farm_runoff_m3 / 100.0, 2)

    # Crop seasonal water requirement estimate (average Konkan mixed rotation: 700mm)
    crop_water_need_m3 = round(0.70 * total_area_sqm, 1)
    crop_water_need_lakh_liters = round(crop_water_need_m3 / 100.0, 2)

    # Emergency dry-spell protection reserve (need ~100mm protective depth for 2 critical irrigations)
    critical_reserve_m3 = round(0.10 * total_area_sqm, 1)

    # Aquifer recharge math: Specific yield Sy for fractured basalt is ~0.04
    potential_recharge_volume_m3 = round(total_farm_runoff_m3 * 0.35, 1)
    water_table_rise_meters = round(min(4.5, potential_recharge_volume_m3 / (total_area_sqm * 0.04 + 1.0)), 1)

    # Size on-farm structures
    farm_pond_spec = _size_farm_pond(total_area_acres, critical_reserve_m3, soil_profile)
    jalkund_spec = _size_jalkund(total_area_acres)
    cct_spec = _size_cct_trenches(total_area_sqm, soil_profile)
    well_recharge_spec = _size_aquifer_intervention(total_farm_runoff_m3, existing_water_source, soil_profile)

    return {
        "farm_area": {
            "acres": acres,
            "gunthas": gunthas,
            "total_gunthas": total_gunthas,
            "total_acres": total_area_acres,
            "area_sqm": round(total_area_sqm, 1)
        },
        "rainfall_scenario": {
            "normal_annual_rainfall_mm": annual_rainfall_mm,
            "effective_rainfall_mm": round(effective_rainfall_mm, 1),
            "climate_deficit_pct": rainfall_deficit_pct
        },
        "hydrology": {
            "runoff_coefficient_c": c_factor,
            "total_harvestable_runoff_m3": total_farm_runoff_m3,
            "total_harvestable_runoff_lakh_liters": total_farm_runoff_lakh_liters,
            "crop_seasonal_demand_m3": crop_water_need_m3,
            "emergency_dry_spell_reserve_m3": critical_reserve_m3,
            "aquifer_recharge_volume_m3": potential_recharge_volume_m3,
            "water_table_elevation_m": water_table_rise_meters
        },
        "structures": {
            "farm_pond": farm_pond_spec,
            "well_recharge_filter": well_recharge_spec,
            "jalkund": jalkund_spec,
            "contour_trenches": cct_spec
        }
    }


def _size_aquifer_intervention(runoff_m3: float, water_source: str, soil: dict) -> Dict[str, Any]:
    """Size hydrogeological aquifer intervention customized to farmer's water asset situation."""
    if water_source in ["rainfed", "no_asset", "plan_new_well"]:
        # Farmer has NO existing well or wants to tap the aquifer
        return {
            "type": "new_well_aquifer_tap",
            "name_en": "New Irrigation Dug-Well Tapping Aquifer + Runoff Silt Chamber",
            "name_mr": "नवीन विहीर खोदणे (भूजल साठ्याचा उपसा) व जल पुनर्भरण यंत्रणा",
            "dimensions": "६.० मीटर व्यास × १४ ते १८ मीटर खोली (मुरुम व भेगाळलेल्या बेसाल्ट खडकाचा थर)",
            "dimensions_en": "6.0m diameter × 14–18m depth (into weathered murum & fractured basalt)",
            "filter_pack_spec": "पावसाळ्यात शेतातून वाहणारे जास्तीचे पाणी गाळण्यासाठी दगडी गाळ-सापळा (Silt Trap) व विहिरीत थेट पाणी सोडण्यासाठी रिव्हर ग्रॅव्हल व वाळूचे ३ थर.",
            "recharge_capacity_m3": min(4200.0, round(runoff_m3 * 0.45, 1)),
            "water_table_lift_meters": "दर तासाला २,२०० ते ३,५०० लिटर सुरक्षित भूजल उपसा क्षमता",
            "water_table_lift_en": "Safe aquifer yield of 2,200–3,500 Liters/hour",
            "irrigation_extension_days": "रब्बी हंगामात (नोव्हेंबर-फेब्रुवारी) पिकांना हमखास पाणी व उन्हाळ्यात फळबाग जगवणे",
            "estimated_cost_inr": 400000,
            "eligible_subsidy_inr": 400000,
            "subsidy_name": "मागेल त्याला नवीन विहीर योजना / बिरसा मुंडा कृषी क्रांती योजना (१००% मोफत - ₹४ लाख)",
            "guidance_mr": "तुमच्याकडे सध्या पाण्याचा स्त्रोत नसल्यास शासनाच्या १००% अनुदानातून भूजलाचा वेध घेऊन नवीन विहीर खोदा आणि पावसाळ्यात शेततळ्याचे पाणी गाळून विहिरीत सोडा.",
            "guidance_en": "Since you have no existing water asset, dig a new irrigation well under 100% Govt subsidy and channel filtered monsoon runoff into it."
        }
    elif water_source == "borewell":
        return {
            "type": "borewell_casing_recharge",
            "name_en": "Borewell Deep Aquifer Casing Recharge Shaft",
            "name_mr": "कूपनलिका (बोअरवेल) खोल भूजल पुनर्भरण शाफ्ट",
            "dimensions": "२.० मी × २.० मी × २.५ मी खोलीचा खड्डा, केसिंग पाईपला ५ मिमी छिद्रे व व्ही-वायर मेश जाळी",
            "dimensions_en": "2.0m × 2.0m × 2.5m pit around slotted casing pipe with V-wire mesh",
            "filter_pack_spec": "तळाशी ४० मिमी खडी, मध्यभागी २० मिमी ग्रॅव्हल, वर ३०० मिमी जाड वाळूचा थर व नायलॉन मेश फिल्टर.",
            "recharge_capacity_m3": min(4500.0, round(runoff_m3 * 0.40, 1)),
            "water_table_lift_meters": "खोल बेसाल्ट भेगांमध्ये +३.५ ते ५.० मीटर भूजल पातळी वाढ",
            "water_table_lift_en": "+3.5m to +5.0m water-table rise in deep basalt fractures",
            "irrigation_extension_days": "उन्हाळ्यात बोअरवेल कोरडी पडण्यापासून १००% संरक्षण",
            "estimated_cost_inr": 32000,
            "eligible_subsidy_inr": 25000,
            "subsidy_name": "जीएसडीए भूजल पुनर्भरण अनुदान योजना (₹२५,०००)",
            "guidance_mr": "बोअरवेलच्या सभोवताली पुनर्भरण खड्डा करून शेतातील स्वच्छ पाणी खोल खडकात मुरवा, जेणेकरून उन्हाळ्यात बोअरवेल आटणार नाही.",
            "guidance_en": "Build a recharge pit around the borewell casing to inject filtered rainwater into deep rock fractures so the borewell does not run dry in summer."
        }
    else:
        # Standard open well recharge filter
        return {
            "type": "dug_well_recharge",
            "name_en": "Dug Well Recharge 3-Tier Graded Filter Chamber",
            "name_mr": "विहीर जल पुनर्भरण ३-स्तर फिल्टर चेंबर",
            "dimensions": "२.५ मी लांबी × २.० मी रुंदी × २.० मी खोलीचे पक्के बांधकाम चेंबर",
            "dimensions_en": "2.5m × 2.0m × 2.0m masonry 3-tier graded filter chamber",
            "filter_pack_spec": "तळाशी ४०० मिमी बेसाल्ट खडी (४० मिमी), मध्यभागी ४०० मिमी ग्रॅव्हल (२० मिमी), वर ३०० मिमी जाड वाळू व १५० जीएसएम जिओटेक्सटाईल मेम्ब्रेन.",
            "recharge_capacity_m3": min(3500.0, round(runoff_m3 * 0.40, 1)),
            "water_table_lift_meters": "विहिरीच्या पाणी पातळीत +२.५ ते +३.८ मीटर वाढ",
            "water_table_lift_en": "+2.5m to +3.8m rise in open well water level",
            "irrigation_extension_days": "विहिरीतील पाणी एप्रिल/मे महिन्यापर्यंत ६० ते ७५ दिवस जास्त टिकते",
            "estimated_cost_inr": 28500,
            "eligible_subsidy_inr": 25000,
            "subsidy_name": "विहीर पुनर्भरण शासकीय अनुदान योजना (₹२५,०००)",
            "guidance_mr": "शेतातील पावसाचे गाळलेले पाणी थेट विहिरीच्या भेगांमध्ये मुरवून उन्हाळ्यात उपशाची क्षमता वाढवा.",
            "guidance_en": "Channel filtered monsoon runoff into your existing open well to replenish basalt fractures and extend summer irrigation by 60–75 days."
        }


def _size_farm_pond(acres: float, needed_m3: float, soil: dict) -> Dict[str, Any]:
    """Size a Farm Pond (Shet Tale) with 1:1.5 side slopes and 500-micron UV geomembrane lining."""
    if acres < 1.0:
        length, width, depth = 15.0, 15.0, 2.5
        capacity_m3 = 450
    elif acres <= 2.5:
        length, width, depth = 20.0, 20.0, 3.0
        capacity_m3 = 1000
    elif acres <= 5.0:
        length, width, depth = 30.0, 30.0, 3.0
        capacity_m3 = 2400
    else:
        length, width, depth = 34.0, 34.0, 3.5
        capacity_m3 = 3600

    # Trapezoidal excavation math with 1.5:1 side slope
    side_slope = 1.5
    bottom_l = max(4.0, length - (2 * side_slope * depth))
    bottom_w = max(4.0, width - (2 * side_slope * depth))
    actual_volume = round(((length * width) + (bottom_l * bottom_w)) / 2.0 * depth, 1)

    # Geomembrane lining surface area in sqm (base + sloping sides + 0.5m anchor trench)
    slope_length = math.sqrt((side_slope * depth)**2 + depth**2)
    lining_sqm = round((bottom_l * bottom_w) + 2 * slope_length * (length + width) + 80.0, 1)

    # Cost estimates (standard Maharashtra GSDA & Agri Dept DSR rates)
    excavation_cost = int(actual_volume * 85)       # ₹85 per m3 machine excavation
    lining_cost = int(lining_sqm * 95)              # ₹95 per sqm 500-micron UV sheet + installation
    inlet_silt_trap_cost = 18000                    # Silt trap + inlet stone pitching
    total_cost = excavation_cost + lining_cost + inlet_silt_trap_cost

    return {
        "name_en": "Plastic-Lined Farm Pond (Shet Tale)",
        "name_mr": "प्लॅस्टिक अस्तरीकरण शेततळे",
        "dimensions": {
            "top_length_m": length,
            "top_width_m": width,
            "depth_m": depth,
            "bottom_length_m": round(bottom_l, 1),
            "bottom_width_m": round(bottom_w, 1),
            "side_slope": "1 : 1.5"
        },
        "storage_capacity_m3": actual_volume,
        "storage_capacity_lakh_liters": round(actual_volume / 100.0, 2),
        "protective_irrigations_provided": round(actual_volume / max(50.0, acres * 200.0), 1),
        "specifications": {
            "excavation_volume_m3": actual_volume,
            "lining_area_sqm": lining_sqm,
            "liner_grade": "500-Micron Multi-layer UV Stabilized ISI Geomembrane (IS:15351)",
            "inlet_specs": "Stone-pitched masonry inlet chamber with basalt silt-trap catchpit",
            "outlet_specs": "Spillway cut into undisturbed natural ground to prevent embankment breach"
        },
        "costs": {
            "excavation_inr": excavation_cost,
            "lining_inr": lining_cost,
            "inlet_silt_trap_inr": inlet_silt_trap_cost,
            "total_estimated_inr": total_cost
        }
    }


def _size_jalkund(acres: float) -> Dict[str, Any]:
    """Size a micro-harvesting Jalkund for orchard graft survival."""
    return {
        "name_en": "Jalkund Micro-Water Harvesting Tank",
        "name_mr": "जलकुंड (फळबागेसाठी सूक्ष्म जलसाठा)",
        "dimensions": "5m × 5m × 2m depth",
        "capacity_liters": 45000,
        "capacity_m3": 45.0,
        "recommended_for": "Alphonso Mango & Cashew sapling survival on hill slopes",
        "liner_type": "300-Micron Silpaulin / HDPE sheet with brick rim anchoring",
        "trees_supported_summer": "80 to 120 orchard tree grafts for 90 dry days",
        "estimated_cost_inr": 12500
    }


def _size_cct_trenches(area_sqm: float, soil: dict) -> Dict[str, Any]:
    """Size continuous contour trenches for hill slopes."""
    running_meters = round(math.sqrt(area_sqm) * 2.5, 0)
    return {
        "name_en": "Continuous Contour Trenches (CCT) & Stone Bunds",
        "name_mr": "सलग समपातळी चर व दगडी बांध",
        "running_length_meters": running_meters,
        "trench_cross_section": "0.5m width × 0.5m depth along contour line",
        "purpose": "Intercepts steep slope runoff, prevents soil erosion, and recharges valley dug wells",
        "cost_estimate_inr": int(running_meters * 90)
    }

