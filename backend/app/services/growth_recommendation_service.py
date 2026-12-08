
import pandas as pd

from app.services.growth_analytics_service import load_growth_data
from app.services.customer_segmentation_service import build_customer_segments


def safe_number(value, default=0):
    """Convert a value into a safe numeric value."""
    result = pd.to_numeric(value, errors="coerce")

    if pd.isna(result):
        return default

    return float(result)


def build_growth_recommendations():
    """
    Generate data-driven business recommendations from historical CSV data.

    Estimated opportunity is an illustrative scenario:
    5% of the relevant historical segment revenue.
    It is not guaranteed or forecast revenue.
    """

    data = load_growth_data()
    segmentation = build_customer_segments()

    customers = data["customer_analytics"].copy()
    segments = segmentation["summary"].copy()
    campaigns = data["campaigns"].copy()

    recommendations = []

    def add_recommendation(
        title,
        category,
        priority,
        insight,
        supporting_data,
        action,
        customer_count=0,
        historical_revenue=0,
        opportunity_rate=0.05,
    ):
        historical_revenue = safe_number(historical_revenue)

        estimated_opportunity = (
            round(historical_revenue * opportunity_rate, 2)
            if historical_revenue > 0
            else None
        )

        recommendations.append({
            "title": title,
            "category": category,
            "priority": priority,
            "insight": insight,
            "supporting_data": supporting_data,
            "recommended_action": action,
            "affected_customers": int(customer_count),
            "historical_revenue": round(historical_revenue, 2),
            "estimated_opportunity": estimated_opportunity,
            "opportunity_assumption": (
                "Illustrative 5% scenario based on historical revenue; "
                "not guaranteed revenue."
                if estimated_opportunity is not None
                else "Insufficient historical revenue to estimate."
            ),
        })

    # -------------------------------------------------
    # 1. Customer segment recommendations
    # -------------------------------------------------

    segment_actions = {
        "Potential Loyalists": {
            "title": "Convert Potential Loyalists into Loyal Customers",
            "category": "Customer Retention",
            "priority": "High",
            "action": (
                "Create personalized repeat-purchase campaigns, "
                "loyalty rewards and product recommendations."
            ),
        },
        "Hibernating": {
            "title": "Reactivate Hibernating Customers",
            "category": "Customer Reactivation",
            "priority": "High",
            "action": (
                "Run targeted win-back campaigns with personalized "
                "product suggestions and limited-time incentives."
            ),
        },
        "At Risk": {
            "title": "Protect At-Risk Customers",
            "category": "Churn Prevention",
            "priority": "High",
            "action": (
                "Prioritize retention communication and identify "
                "reasons for reduced purchasing activity."
            ),
        },
        "Loyal Customers": {
            "title": "Strengthen Loyal Customer Relationships",
            "category": "Customer Loyalty",
            "priority": "Medium",
            "action": (
                "Offer VIP benefits, early access and referral "
                "programs to encourage continued engagement."
            ),
        },
        "Never Purchased": {
            "title": "Convert Visitors into First-Time Buyers",
            "category": "Customer Conversion",
            "priority": "Medium",
            "action": (
                "Test welcome campaigns, product education and "
                "first-purchase incentives."
            ),
        },
        "New Customers": {
            "title": "Encourage the Second Purchase",
            "category": "Customer Retention",
            "priority": "Medium",
            "action": (
                "Use post-purchase follow-ups and relevant "
                "cross-sell recommendations."
            ),
        },
        "Regular Customers": {
            "title": "Increase Repeat Purchase Frequency",
            "category": "Customer Growth",
            "priority": "Medium",
            "action": (
                "Test personalized recommendations and "
                "replenishment reminders."
            ),
        },
        "Champions": {
            "title": "Reward Your Best Customers",
            "category": "Customer Loyalty",
            "priority": "Medium",
            "action": (
                "Provide exclusive benefits and encourage "
                "referrals and advocacy."
            ),
        },
    }

    for _, segment in segments.iterrows():
        name = str(segment["segment"])
        config = segment_actions.get(name)

        if not config:
            continue

        customer_count = safe_number(segment["customer_count"])
        revenue = safe_number(segment["total_revenue"])
        recency = segment.get("average_recency_days")

        supporting_data = {
            "segment": name,
            "customer_count": int(customer_count),
            "customer_percentage": safe_number(
                segment.get("customer_percentage")
            ),
            "average_revenue": round(
                safe_number(segment.get("average_revenue")), 2
            ),
            "average_frequency": round(
                safe_number(segment.get("average_frequency")), 2
            ),
            "average_recency_days": (
                round(safe_number(recency), 2)
                if pd.notna(recency)
                else None
            ),
        }

        add_recommendation(
            title=config["title"],
            category=config["category"],
            priority=config["priority"],
            insight=(
                f"{name} contains {int(customer_count):,} customers "
                f"({supporting_data['customer_percentage']}% of customers)."
            ),
            supporting_data=supporting_data,
            action=config["action"],
            customer_count=customer_count,
            historical_revenue=revenue,
        )

    # -------------------------------------------------
    # 2. Cart activity without recorded purchase
    # -------------------------------------------------

    cart_without_purchase = customers[
        (customers["total_cart_additions"] > 0)
        & (customers["transaction_count"] == 0)
    ]

    cart_customer_count = len(cart_without_purchase)

    if cart_customer_count > 0:
        add_recommendation(
            title="Investigate Cart Activity Without Purchases",
            category="Conversion Optimization",
            priority="High",
            insight=(
                f"{cart_customer_count:,} customers have recorded "
                "cart additions but no recorded transactions."
            ),
            supporting_data={
                "customers_with_cart_activity_without_purchase":
                    cart_customer_count,
                "total_cart_additions": int(
                    cart_without_purchase["total_cart_additions"].sum()
                ),
            },
            action=(
                "Investigate checkout friction, payment failures, "
                "shipping costs and checkout usability."
            ),
            customer_count=cart_customer_count,
        )

    # -------------------------------------------------
    # 3. Website bounce rate
    # -------------------------------------------------

    average_bounce_rate = safe_number(
        customers["bounce_rate"].mean()
    )

    if average_bounce_rate >= 0.50:
        add_recommendation(
            title="Improve Website Session Engagement",
            category="Website Optimization",
            priority="High",
            insight=(
                f"The average customer-level bounce rate is "
                f"{average_bounce_rate:.1%}."
            ),
            supporting_data={
                "average_bounce_rate": round(average_bounce_rate, 4),
                "average_pages_viewed": round(
                    safe_number(customers["average_pages_viewed"].mean()),
                    2,
                ),
            },
            action=(
                "Review landing-page relevance, page speed, "
                "navigation and mobile experience."
            ),
            customer_count=len(customers),
        )

    # -------------------------------------------------
    # 4. Discount usage
    # -------------------------------------------------

    average_discount_rate = safe_number(
        customers["discount_rate"].mean()
    )

    if average_discount_rate >= 0.50:
        add_recommendation(
            title="Review Discount Dependency",
            category="Pricing Optimization",
            priority="Medium",
            insight=(
                f"The average customer discount-applied transaction "
                f"rate is {average_discount_rate:.1%}."
            ),
            supporting_data={
                "average_discount_rate": round(
                    average_discount_rate, 4
                ),
            },
            action=(
                "Compare discounted and non-discounted order values "
                "before expanding discount campaigns. Test loyalty "
                "benefits and bundles as alternatives."
            ),
            customer_count=len(customers),
        )

    # -------------------------------------------------
    # 5. Marketing campaign budget overview
    # -------------------------------------------------

    campaign_count = len(campaigns)
    total_campaign_budget = safe_number(
        campaigns["campaign_budget"].sum()
    )

    if campaign_count > 0:
        add_recommendation(
            title="Review Marketing Campaign Budget Allocation",
            category="Marketing Optimization",
            priority="Medium",
            insight=(
                f"{campaign_count} campaigns have a combined recorded "
                f"budget of {total_campaign_budget:,.2f}."
            ),
            supporting_data={
                "campaign_count": campaign_count,
                "total_campaign_budget": round(
                    total_campaign_budget, 2
                ),
                "campaign_types": (
                    campaigns["campaign_type"]
                    .value_counts()
                    .to_dict()
                ),
            },
            action=(
                "Track campaign-level conversions and revenue before "
                "reallocating budgets. Current data does not establish "
                "campaign ROI."
            ),
        )

    # -------------------------------------------------
    # Final response
    # -------------------------------------------------

    priority_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3,
    }

    recommendations.sort(
        key=lambda item: priority_order.get(
            item["priority"], 4
        )
    )

    return {
        "success": True,
        "analysis_reference_date": (
            segmentation["reference_date"].isoformat()
        ),
        "total_customers_analyzed": int(len(customers)),
        "total_recommendations": len(recommendations),
        "estimated_opportunity_note": (
            "Estimated opportunity is an illustrative 5% scenario "
            "of relevant historical segment revenue. It is not a "
            "guaranteed result or a revenue forecast."
        ),
        "recommendations": recommendations,
    }
