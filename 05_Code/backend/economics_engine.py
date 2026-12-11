"""Live Financial Economics, APMC Mandi Revenue, and Downside Risk Engine.
Multiplies acreage and dynamic crop yields by live APMC prices and calculates itemized cultivation costs.
"""

from __future__ import annotations
from typing import Any, Dict, List

# Standard Cost of Cultivation per Acre in Konkan (Maharashtra State Agri Cost Committee DSR baselines)
COST_OF_CULTIVATION_PER_ACRE = {
    "paddy_karjat": {
        "seeds": 1600,
        "land_prep_tractor": 4200,
        "fertilizers_manure": 3800,
        "plant_protection": 1400,
        "labor_transplanting_harvest": 9500,
        "irrigation_electricity": 1000,
        "total_cost_per_acre": 21500
    },
    "paddy_wada_kolam": {
        "seeds": 2200,
        "land_prep_tractor": 4200,
        "fertilizers_manure": 4400,
        "plant_protection": 1800,
        "labor_transplanting_harvest": 10500,
        "irrigation_electricity": 1200,
        "total_cost_per_acre": 24300
    },
    "finger_millet_nachani": {
        "seeds": 600,
        "land_prep_tractor": 2500,
        "fertilizers_manure": 1800,
        "plant_protection": 600,
        "labor_transplanting_harvest": 5200,
        "irrigation_electricity": 0,
        "total_cost_per_acre": 10700
    },
    "konkan_wal": {
        "seeds": 2400,
        "land_prep_tractor": 0,    # Zero-tillage relay broadcasting!
        "fertilizers_manure": 1000,
        "plant_protection": 1200,
        "labor_transplanting_harvest": 4200,
        "irrigation_electricity": 0,
        "total_cost_per_acre": 8800
    },
    "kulith_horsegram": {
        "seeds": 1200,
        "land_prep_tractor": 0,    # Zero tillage
        "fertilizers_manure": 800,
        "plant_protection": 600,
        "labor_transplanting_harvest": 3400,
        "irrigation_electricity": 0,
        "total_cost_per_acre": 6000
    },
    "watermelon": {
        "seeds": 7500,
        "land_prep_tractor": 4500,
        "fertilizers_manure": 6500,
        "plant_protection": 4200,
        "labor_transplanting_harvest": 8500,
        "irrigation_electricity": 3500,
        "total_cost_per_acre": 34700
    },
    "alphonso_mango": {
        "seeds": 4000,             # Annual maintenance / pruning / grafting
        "land_prep_tractor": 2500,
        "fertilizers_manure": 12000,
        "plant_protection": 18500, # Critical for powdery mildew / thrips / anthracnose
        "labor_transplanting_harvest": 16000,
        "irrigation_electricity": 4500,
        "total_cost_per_acre": 57500
    },
    "cashew_raw_nuts": {
        "seeds": 2000,
        "land_prep_tractor": 1500,
        "fertilizers_manure": 5500,
        "plant_protection": 4200,
        "labor_transplanting_harvest": 6500,
        "irrigation_electricity": 1200,
        "total_cost_per_acre": 20900
    }
}


def calculate_farm_financials(
    acres: float,
    gunthas: float,
    recommended_crops: List[Dict[str, Any]],
    live_mandi: Dict[str, Any],
    enso_data: Dict[str, Any],
    farm_pond_cost: int = 0
) -> Dict[str, Any]:
    """Calculate farm budget, gross revenue, net profit, and risk tolerance."""
    total_acres = round(acres + (gunthas / 40.0), 2)
    commodities = live_mandi.get("commodities", {})

    crop_financials = []
    total_investment = 0
    total_revenue_normal = 0
    total_revenue_elnino = 0

    for crop in recommended_crops:
        ckey = crop.get("commodity_key", "paddy_karjat")
        mandi_info = commodities.get(ckey, {})

        # Live modal price from Mandi
        modal_price = mandi_info.get("modal_price", 2800)
        min_price = mandi_info.get("min_price", 2500)
        max_price = mandi_info.get("max_price", 3200)
        unit = mandi_info.get("unit", "quintal")

        # Cultivation cost breakdown
        cost_breakdown = COST_OF_CULTIVATION_PER_ACRE.get(ckey, {
            "seeds": 2000, "land_prep_tractor": 3000, "fertilizers_manure": 4000,
            "plant_protection": 2000, "labor_transplanting_harvest": 8000,
            "irrigation_electricity": 1000, "total_cost_per_acre": 20000
        })

        cost_per_acre = cost_breakdown["total_cost_per_acre"]
        total_crop_cost = int(cost_per_acre * total_acres)

        # Expected farm yield
        yield_normal = crop.get("total_farm_expected_yield_normal", 20.0)
        yield_elnino = crop.get("total_farm_expected_yield_elnino", 16.0)

        # Gross revenue
        revenue_normal = int(yield_normal * modal_price)
        # In El Niño years, reduced market supply often pushes prices up by 8-15%
        elnino_price_premium = 1.08 if enso_data.get("oni_anomaly", 0) >= 0.5 else 1.0
        revenue_elnino = int(yield_elnino * (modal_price * elnino_price_premium))

        net_profit_normal = revenue_normal - total_crop_cost
        net_profit_elnino = revenue_elnino - total_crop_cost

        crop_financials.append({
            "crop_name": crop.get("name_en"),
            "crop_name_mr": crop.get("name_mr"),
            "commodity_key": ckey,
            "pricing": {
                "live_modal_price": modal_price,
                "price_range": f"₹{min_price:,} - ₹{max_price:,}",
                "unit": unit,
                "benchmarked_market": mandi_info.get("markets", ["APMC Vashi"])[0]
            },
            "costs": {
                "cost_per_acre": cost_per_acre,
                "total_crop_investment": total_crop_cost,
                "breakdown": cost_breakdown
            },
            "normal_scenario": {
                "expected_yield": f"{yield_normal} {unit}s",
                "gross_revenue": revenue_normal,
                "net_profit": net_profit_normal,
                "roi_pct": round((net_profit_normal / max(1, total_crop_cost)) * 100, 1)
            },
            "elnino_scenario": {
                "expected_yield": f"{yield_elnino} {unit}s",
                "gross_revenue": revenue_elnino,
                "net_profit": net_profit_elnino,
                "profit_difference_inr": net_profit_elnino - net_profit_normal,
                "roi_pct": round((net_profit_elnino / max(1, total_crop_cost)) * 100, 1)
            }
        })

        total_investment += total_crop_cost
        total_revenue_normal += revenue_normal
        total_revenue_elnino += revenue_elnino

    # Farm Pond Payback calculation
    pond_payback_years = None
    if farm_pond_cost > 0:
        annual_drought_loss_prevented = max(15000, total_revenue_normal - total_revenue_elnino)
        pond_payback_years = round(farm_pond_cost / max(1, annual_drought_loss_prevented), 1)

    return {
        "status": "success",
        "total_farm_acres": total_acres,
        "crops_evaluated": crop_financials,
        "aggregate_summary": {
            "total_cultivation_investment_inr": total_investment,
            "normal_year_net_profit_inr": total_revenue_normal - total_investment,
            "elnino_year_net_profit_inr": total_revenue_elnino - total_investment,
            "drought_risk_margin_pct": round(((total_revenue_normal - total_revenue_elnino) / max(1, total_revenue_normal)) * 100, 1),
            "farm_pond_capital_payback_years": pond_payback_years
        }
    }

