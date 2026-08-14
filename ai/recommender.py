def generate_recommendations(customer, interactions):
    """
    Lightweight explainable recommendation engine.
    This is intentionally simple and portfolio-friendly:
    recommendations are based on observed interaction patterns,
    purchase value and sentiment.
    """

    if not interactions:
        return [
            {
                "title": "Welcome Journey",
                "reason": "No previous interactions are available.",
                "action": "Show onboarding content and a starter offer."
            }
        ]

    recommendations = []

    purchases = [
        x for x in interactions
        if x["interaction_type"].lower() == "purchase"
    ]

    viewed_products = [
        x["product"] for x in interactions
        if x.get("product")
    ]

    total_spend = sum(x["amount"] for x in interactions)

    if total_spend >= 10000:
        recommendations.append({
            "title": "Premium Loyalty Offer",
            "reason": "Customer has a high cumulative interaction value.",
            "action": "Offer loyalty benefits or a premium plan."
        })

    if viewed_products:
        recommendations.append({
            "title": "Related Product",
            "reason": f"Customer previously interacted with {viewed_products[-1]}.",
            "action": "Recommend a complementary product or service."
        })

    negative = sum(
        1 for x in interactions
        if (x.get("sentiment") or "").lower() == "negative"
    )

    if negative:
        recommendations.append({
            "title": "Service Recovery",
            "reason": "A negative interaction was detected.",
            "action": "Prioritize support follow-up before promotional messaging."
        })

    if purchases:
        recommendations.append({
            "title": "Repeat Purchase",
            "reason": "Customer has a purchase history.",
            "action": "Recommend replenishment or a related offering."
        })

    if not recommendations:
        recommendations.append({
            "title": "Engagement Campaign",
            "reason": "Customer has activity but no strong preference signal.",
            "action": "Send personalized educational or promotional content."
        })

    return recommendations[:4]
