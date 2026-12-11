"""Live Maharashtra Government Agricultural Subsidy and Policy Matcher.
Matches farmer's landholding and chosen assets with Magel Tyala Shet Tale, Bhausaheb Fundkar, and PMKSY.
"""

from __future__ import annotations
from typing import Any, Dict, List


def match_subsidies(
    acres: float,
    gunthas: float,
    farm_pond_cost: int = 0,
    has_orchard: bool = True,
    water_source: str = "rainfed"
) -> Dict[str, Any]:
    """Match farmer profile against Maharashtra State and Central agricultural schemes."""
    total_acres = round(acres + (gunthas / 40.0), 2)
    total_ha = round(total_acres * 0.404686, 2)

    # Classify farmer category under Maharashtra Revenue rules
    if total_acres <= 2.5:
        farmer_category = "Marginal Farmer (अल्पभूधारक)"
        drip_subsidy_rate = 0.55  # 55% PMKSY subsidy
    elif total_acres <= 5.0:
        farmer_category = "Small Farmer (लहान शेतकरी)"
        drip_subsidy_rate = 0.55
    else:
        farmer_category = "Medium / Large Farmer (इतर शेतकरी)"
        drip_subsidy_rate = 0.45

    schemes: List[Dict[str, Any]] = []

    # 1. Magel Tyala Shet Tale (मागेल त्याला शेततळे)
    if total_acres >= 0.5 and farm_pond_cost > 0:
        # Standard slab: ₹75,000 excavation + ₹75,000 plastic lining
        max_pond_grant = 150000
        eligible_pond_subsidy = min(farm_pond_cost, max_pond_grant)
        farmer_share = max(0, farm_pond_cost - eligible_pond_subsidy)

        schemes.append({
            "scheme_id": "magel_tyala_shet_tale",
            "name_en": "Magel Tyala Shet Tale (On-Demand Farm Pond)",
            "name_mr": "मागेल त्याला शेततळे व प्लॅस्टिक अस्तरीकरण योजना",
            "department": "Department of Agriculture, Government of Maharashtra",
            "eligibility_status": "Eligible (पात्र)",
            "criteria": "Minimum 0.50 acre landholding; valid 7/12 and 8-A extract.",
            "subsidy_amount_inr": eligible_pond_subsidy,
            "total_structure_cost_inr": farm_pond_cost,
            "farmer_out_of_pocket_inr": farmer_share,
            "benefit_details": "₹75,000 direct bank transfer for pond excavation + ₹75,000 for 500-micron ISI plastic geomembrane lining.",
            "required_documents": ["7/12 Land Extract (सातबारा)", "8-A Extract (८-अ उतारा)", "Aadhaar Card", "Bank Passbook Copy", "No-Dues Certificate"],
            "application_portal": "https://mahadbt.maharashtra.gov.in"
        })

    # 2. Bhausaheb Fundkar Fruit Plantation Scheme (भाऊसाहेब फुंडकर फळबाग लागवड)
    if total_acres >= 0.5:
        # 100% subsidy for Alphonso Mango / Cashew / Coconut
        plantation_cost_per_acre = 65000
        total_plantation_grant = int(plantation_cost_per_acre * min(2.5, total_acres))

        schemes.append({
            "scheme_id": "bhausaheb_fundkar_falbag",
            "name_en": "Bhausaheb Fundkar Fruit Plantation Scheme",
            "name_mr": "भाऊसाहेब फुंडकर फळबाग लागवड योजना (१००% अनुदान)",
            "department": "Horticulture Division, Maharashtra Agri Dept",
            "eligibility_status": "Eligible (पात्र)",
            "criteria": "Farmer owning land from 0.20 ha up to 10 ha with clear title.",
            "subsidy_amount_inr": total_plantation_grant,
            "total_structure_cost_inr": total_plantation_grant,
            "farmer_out_of_pocket_inr": 0,
            "benefit_details": "100% financial grant distributed across 3 years (Year 1: 50%, Year 2: 30%, Year 3: 20%) for Alphonso Mango, Cashew, or Coconut grafts, pit excavation, organic manure, and plant protection.",
            "required_documents": ["7/12 Extract", "8-A Extract", "Aadhaar Linked Bank Account", "Affidavit for 3-Year Maintenance"],
            "application_portal": "https://mahadbt.maharashtra.gov.in"
        })

    # 3. PMKSY - Per Drop More Crop (ठिबक सिंचन अनुदान)
    drip_system_cost = int(38000 * total_acres)
    drip_subsidy_amount = int(drip_system_cost * drip_subsidy_rate)

    schemes.append({
        "scheme_id": "pmksy_micro_irrigation",
        "name_en": "PMKSY - Drip & Micro-Irrigation Subsidy",
        "name_mr": "प्रधानमंत्री कृषी सिंचन योजना (ठिबक सिंचन ५५% अनुदान)",
        "department": "Ministry of Agriculture & Farmers Welfare / State Agri Dept",
        "eligibility_status": "Eligible (पात्र)",
        "criteria": f"Farmer category: {farmer_category}. Drip subsidy slab: {int(drip_subsidy_rate * 100)}%.",
        "subsidy_amount_inr": drip_subsidy_amount,
        "total_structure_cost_inr": drip_system_cost,
        "farmer_out_of_pocket_inr": drip_system_cost - drip_subsidy_amount,
        "benefit_details": f"{int(drip_subsidy_rate * 100)}% capital subsidy directly credited to DBT account for inline drip tubing, disc filters, venturi injector, and pressure regulators.",
        "required_documents": ["7/12 Extract", "Water Source Certificate (Well / Farm Pond / River)", "Electricity Bill (if electric pump installed)", "Quotation from Authorized Drip Vendor"],
        "application_portal": "https://mahadbt.maharashtra.gov.in"
    })

    # 4. Conditional Scheme based on Water Asset & Aquifer Tapping Plan
    if water_source in ["rainfed", "no_asset", "plan_new_well"]:
        # Farmer has NO existing water asset or plans to tap aquifer: Eligible for New Well Scheme!
        schemes.append({
            "scheme_id": "new_well_subsidy",
            "name_en": "Magel Tyala Navin Vihir / Birsa Munda / Dr. Ambedkar New Well Scheme",
            "name_mr": "मागेल त्याला नवीन सिंचन विहीर योजना (नवीन विहीर खोदणे)",
            "department": "Agriculture & Social Justice Dept, Govt of Maharashtra",
            "eligibility_status": "Eligible (पात्र - कोरडवाहू शेतकरी)",
            "criteria": "Farmer having NO existing functional irrigation well on the 7/12 extract.",
            "subsidy_amount_inr": 400000,
            "total_structure_cost_inr": 400000,
            "farmer_out_of_pocket_inr": 0,
            "benefit_details": "१००% शासकीय अनुदान (₹४,००,०००): भूजलाचा उपसा करण्यासाठी नवीन विहीर खोदकाम, सिमेंट रिंग/बांधकाम व पंपसेट यासाठी संपूर्ण निधी थेट खात्यात वर्ग.",
            "required_documents": ["7/12 Land Extract (सातबारा)", "8-A Extract (८-अ)", "No Well Affidavit (विहीर नसल्याचे प्रमाणपत्र)", "Aadhaar Card", "Bank Passbook"],
            "application_portal": "https://mahadbt.maharashtra.gov.in"
        })
    else:
        # Farmer HAS an existing well/borewell: Eligible for Aquifer Recharge Chamber!
        schemes.append({
            "scheme_id": "well_recharge_subsidy",
            "name_en": "Dug Well / Borewell Artificial Aquifer Recharge Grant",
            "name_mr": "विहीर व कूपनलिका भूजल पुनर्भरण अनुदान योजना",
            "department": "Groundwater Surveys and Development Agency (GSDA) & Soil Conservation",
            "eligibility_status": "Eligible (पात्र)",
            "criteria": "Farmer having an existing dry or seasonal open dug well / borewell with catchment area.",
            "subsidy_amount_inr": 25000,
            "total_structure_cost_inr": 28500,
            "farmer_out_of_pocket_inr": 3500,
            "benefit_details": "₹25,000 grant for constructing a 3-tier graded basalt and sand silt-trap filter chamber directly connected to the well casing to recharge the underground basalt aquifer.",
            "required_documents": ["7/12 Land Extract", "Well Ownership Affidavit", "Aadhaar Card", "Bank Passbook"],
            "application_portal": "https://mahadbt.maharashtra.gov.in"
        })

    total_subsidy_potential = sum(s["subsidy_amount_inr"] for s in schemes)

    return {
        "status": "success",
        "farmer_profile": {
            "total_acres": total_acres,
            "total_hectares": total_ha,
            "category": farmer_category
        },
        "total_potential_subsidy_inr": total_subsidy_potential,
        "eligible_schemes": schemes
    }

