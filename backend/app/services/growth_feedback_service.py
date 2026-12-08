
import pandas as pd

from app.services.growth_analytics_service import load_growth_data


def build_customer_experience_analysis():
    """
    Analyze customer experience using numeric review scores.
    This is rating-based analysis, not text sentiment analysis.
    """

    df = load_growth_data()["customer_analytics"].copy()

    required_columns = [
        "avg_review_score",
        "transaction_count",
        "total_revenue",
        "region",
        "customer_tier",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["avg_review_score"] = pd.to_numeric(
        df["avg_review_score"], errors="coerce"
    )

    df["transaction_count"] = pd.to_numeric(
        df["transaction_count"], errors="coerce"
    ).fillna(0)

    df["total_revenue"] = pd.to_numeric(
        df["total_revenue"], errors="coerce"
    ).fillna(0)

    rated = df.dropna(subset=["avg_review_score"]).copy()

    if rated.empty:
        raise ValueError("No customer review scores are available.")

    # Analytical score bands, not official star-rating labels.
    bins = [-float("inf"), 3.0, 3.5, 4.0, 4.5, float("inf")]
    labels = [
        "Below 3.0",
        "3.0 - 3.49",
        "3.5 - 3.99",
        "4.0 - 4.49",
        "4.5 and above",
    ]

    rated["experience_band"] = pd.cut(
        rated["avg_review_score"],
        bins=bins,
        labels=labels,
        right=False,
    )

    distribution = (
        rated["experience_band"]
        .value_counts(sort=False)
        .reindex(labels, fill_value=0)
    )

    distribution_data = []

    for band, count in distribution.items():
        distribution_data.append({
            "band": str(band),
            "customers": int(count),
            "percentage": round(
                (int(count) / len(rated)) * 100, 2
            ),
        })

    # Repeat purchase indicator: more than one transaction.
    rated["is_repeat_customer"] = (
        rated["transaction_count"] > 1
    )

    repeat_analysis = []

    for band in labels:
        group = rated[rated["experience_band"] == band]

        if group.empty:
            continue

        repeat_count = int(group["is_repeat_customer"].sum())

        repeat_analysis.append({
            "band": band,
            "customers": int(len(group)),
            "repeat_customers": repeat_count,
            "repeat_rate_pct": round(
                (repeat_count / len(group)) * 100, 2
            ),
            "average_transactions": round(
                float(group["transaction_count"].mean()), 2
            ),
        })

    def grouped_analysis(column):
        result = (
            rated.groupby(column, observed=True)
            .agg(
                customers=("avg_review_score", "size"),
                average_score=("avg_review_score", "mean"),
                repeat_rate=(
                    "is_repeat_customer",
                    "mean",
                ),
            )
            .reset_index()
        )

        result = result.sort_values(
            "average_score", ascending=False
        )

        return [
            {
                "name": str(row[column]),
                "customers": int(row["customers"]),
                "average_score": round(
                    float(row["average_score"]), 2
                ),
                "repeat_rate_pct": round(
                    float(row["repeat_rate"]) * 100, 2
                ),
            }
            for _, row in result.iterrows()
        ]

    average_score = float(rated["avg_review_score"].mean())
    low_score_count = int(
        (rated["avg_review_score"] < 3.0).sum()
    )

    recommendations = []

    if low_score_count > 0:
        recommendations.append({
            "priority": "High",
            "title": "Investigate low experience scores",
            "description": (
                f"{low_score_count:,} customers have scores below 3.0. "
                "Review their purchase journeys and investigate "
                "possible delivery, product, or service issues."
            ),
        })

    recommendations.append({
        "priority": "Medium",
        "title": "Compare experience across customer tiers",
        "description": (
            "Identify customer tiers with lower average scores "
            "and investigate where their experience can improve."
        ),
    })

    recommendations.append({
        "priority": "Medium",
        "title": "Monitor repeat purchasing",
        "description": (
            "Compare repeat-purchase rates across experience bands. "
            "This is an observed association, not proof of causation."
        ),
    })

    return {
        "success": True,
        "analysis_type": "Rating-based Customer Experience Analysis",
        "note": (
            "This analysis uses numeric avg_review_score values. "
            "It does not analyze written feedback or perform NLP "
            "sentiment analysis. Score bands are analytical ranges, "
            "not official star-rating categories."
        ),
        "summary": {
            "total_customers": int(len(df)),
            "rated_customers": int(len(rated)),
            "missing_ratings": int(df["avg_review_score"].isna().sum()),
            "average_score": round(average_score, 2),
            "median_score": round(
                float(rated["avg_review_score"].median()), 2
            ),
            "minimum_score": round(
                float(rated["avg_review_score"].min()), 2
            ),
            "maximum_score": round(
                float(rated["avg_review_score"].max()), 2
            ),
            "low_score_customers": low_score_count,
            "low_score_percentage": round(
                low_score_count / len(rated) * 100, 2
            ),
        },
        "score_distribution": distribution_data,
        "repeat_purchase_analysis": repeat_analysis,
        "region_analysis": grouped_analysis("region"),
        "customer_tier_analysis": grouped_analysis("customer_tier"),
        "recommendations": recommendations,
    }
