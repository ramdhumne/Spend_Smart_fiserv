"""
Recommendation Engine for Spend Smart
Generates personalized saving suggestions with estimated savings.
"""
import pandas as pd


def generate_recommendations(df, patterns, summary):
    """
    Generate actionable recommendations based on detected patterns.
    Returns list of recommendation dicts.
    """
    recommendations = []
    total_spend = summary["total_spend"]
    cat_breakdown = df.groupby("Category")["Amount"].sum().to_dict()

    # --- Food spending rule ---
    food_spend = cat_breakdown.get("Food", 0)
    food_pct = (food_spend / total_spend * 100) if total_spend > 0 else 0
    if food_pct > 25:
        reduction = 0.20
        saving = round(food_spend * reduction, 0)
        recommendations.append({
            "id": "food_reduce",
            "icon": "🍔",
            "title": "Reduce Food Ordering",
            "category": "Food",
            "severity": "high" if food_pct > 35 else "medium",
            "description": f"Food expenses make up {food_pct:.0f}% of your spending (₹{food_spend:,.0f}). "
                           f"Reducing food delivery orders by 20% could save you significantly.",
            "action": "Cook more meals at home and limit food delivery to weekends.",
            "current_spend": food_spend,
            "reduction_pct": reduction * 100,
            "potential_saving": saving,
        })

    # --- Travel spending rule ---
    travel_spend = cat_breakdown.get("Travel", 0)
    travel_pct = (travel_spend / total_spend * 100) if total_spend > 0 else 0
    travel_count = len(df[df["Category"] == "Travel"])
    if travel_count > 10:
        metro_cost = 1500  # approximate monthly metro pass
        saving = round(max(travel_spend * 0.40 - metro_cost, 0), 0)
        if saving > 0:
            recommendations.append({
                "id": "travel_metro",
                "icon": "🚇",
                "title": "Switch to Metro/Public Transport",
                "category": "Travel",
                "severity": "medium",
                "description": f"You took {travel_count} cab rides this month (₹{travel_spend:,.0f}). "
                               f"A monthly metro pass costs ~₹1,500.",
                "action": "Get a metro pass and use cabs only for longer distances or late nights.",
                "current_spend": travel_spend,
                "reduction_pct": 40,
                "potential_saving": saving,
            })

    # --- Weekend spike rule ---
    weekend_patterns = [p for p in patterns if p["type"] == "weekend_spike"]
    if weekend_patterns:
        wp = weekend_patterns[0]
        weekend_excess = round((wp["avg_weekend"] - wp["avg_weekday"]) * 8, 0)  # ~8 weekend days/month
        if weekend_excess > 500:
            recommendations.append({
                "id": "weekend_control",
                "icon": "📅",
                "title": "Control Weekend Spending",
                "category": "General",
                "severity": "medium",
                "description": f"You spend {wp['spike_pct']:.0f}% more on weekends "
                               f"(₹{wp['avg_weekend']:,.0f}/day vs ₹{wp['avg_weekday']:,.0f}/day).",
                "action": "Plan free weekend activities and set a weekend spending limit.",
                "current_spend": round(wp["avg_weekend"] * 8, 0),
                "reduction_pct": 30,
                "potential_saving": round(weekend_excess * 0.5, 0),
            })

    # --- Subscription cleanup ---
    sub_patterns = [p for p in patterns if p["type"] == "subscriptions"]
    if sub_patterns:
        sp = sub_patterns[0]
        if sp["count"] >= 3:
            saving = round(sp["total"] * 0.30, 0)
            recommendations.append({
                "id": "subscriptions_audit",
                "icon": "📺",
                "title": "Audit Your Subscriptions",
                "category": "Subscriptions",
                "severity": "low",
                "description": f"You have {sp['count']} active subscriptions costing ₹{sp['total']:,.0f}/month: "
                               f"{', '.join(sp['services'])}.",
                "action": "Cancel services you haven't used in the last 2 weeks.",
                "current_spend": sp["total"],
                "reduction_pct": 30,
                "potential_saving": saving,
            })

    # --- Shopping control ---
    shop_spend = cat_breakdown.get("Shopping", 0)
    shop_pct = (shop_spend / total_spend * 100) if total_spend > 0 else 0
    if shop_pct > 20:
        saving = round(shop_spend * 0.25, 0)
        recommendations.append({
            "id": "shopping_budget",
            "icon": "🛍️",
            "title": "Set a Shopping Budget",
            "category": "Shopping",
            "severity": "high" if shop_pct > 30 else "medium",
            "description": f"Shopping is {shop_pct:.0f}% of your spending (₹{shop_spend:,.0f}). "
                           f"Impulse purchases may be adding up.",
            "action": "Set a monthly shopping budget and use a 48-hour rule before buying non-essentials.",
            "current_spend": shop_spend,
            "reduction_pct": 25,
            "potential_saving": saving,
        })

    # --- Entertainment control ---
    ent_spend = cat_breakdown.get("Entertainment", 0)
    ent_pct = (ent_spend / total_spend * 100) if total_spend > 0 else 0
    if ent_pct > 15:
        saving = round(ent_spend * 0.20, 0)
        recommendations.append({
            "id": "entertainment_reduce",
            "icon": "🎬",
            "title": "Optimize Entertainment Spending",
            "category": "Entertainment",
            "severity": "low",
            "description": f"Entertainment is {ent_pct:.0f}% of your spending (₹{ent_spend:,.0f}).",
            "action": "Look for free events, matinee shows, and group discounts.",
            "current_spend": ent_spend,
            "reduction_pct": 20,
            "potential_saving": saving,
        })

    # --- Frequent merchant rule ---
    freq_patterns = [p for p in patterns if p["type"] == "frequent_merchant"]
    for fp in freq_patterns:
        saving = round(fp["total"] * 0.15, 0)
        recommendations.append({
            "id": f"freq_{fp['merchant'].lower().replace(' ', '_')}",
            "icon": "🔄",
            "title": f"Reduce {fp['merchant']} Visits",
            "category": "Habitual Spending",
            "severity": "medium",
            "description": f"You visited {fp['merchant']} {fp['count']} times, "
                           f"spending ₹{fp['total']:,.0f}.",
            "action": f"Cut {fp['merchant']} orders by half and prepare alternatives at home.",
            "current_spend": fp["total"],
            "reduction_pct": 15,
            "potential_saving": saving,
        })

    # --- Sort by saving potential ---
    recommendations.sort(key=lambda r: r["potential_saving"], reverse=True)

    return recommendations


def compute_total_savings(recommendations):
    """Sum up potential savings from all recommendations (avoiding double-counting)."""
    seen_categories = set()
    total = 0
    for rec in recommendations:
        cat_key = rec.get("category", rec["id"])
        if cat_key not in seen_categories:
            total += rec["potential_saving"]
            seen_categories.add(cat_key)
    return total


def simulate_savings(df, food_pct=0, travel_pct=0, shopping_pct=0, entertainment_pct=0, subscriptions_pct=0):
    """
    Simulate savings based on user-defined reduction percentages.
    Returns dict with current spend, new spend, savings.
    """
    cat_spend = df.groupby("Category")["Amount"].sum().to_dict()
    total = sum(cat_spend.values())

    reductions = {
        "Food": food_pct / 100,
        "Travel": travel_pct / 100,
        "Shopping": shopping_pct / 100,
        "Entertainment": entertainment_pct / 100,
        "Subscriptions": subscriptions_pct / 100,
    }

    savings_detail = {}
    total_savings = 0
    for cat, spend in cat_spend.items():
        red = reductions.get(cat, 0)
        saved = round(spend * red, 0)
        savings_detail[cat] = {
            "current": spend,
            "reduction": red * 100,
            "saved": saved,
            "new_spend": spend - saved,
        }
        total_savings += saved

    return {
        "current_total": total,
        "total_savings": total_savings,
        "new_total": total - total_savings,
        "annual_savings": total_savings * 12,
        "savings_pct": round(total_savings / total * 100, 1) if total > 0 else 0,
        "detail": savings_detail,
    }
