import pandas as pd

from app.services.growth_analytics_service import load_growth_data


def build_customer_segments():
    data = load_growth_data()
    customers = data["customer_analytics"].copy()

    # Use latest transaction date as the analysis reference date.
    valid_dates = customers["last_purchase"].dropna()

    if valid_dates.empty:
        raise ValueError("No valid purchase dates found in transactions.")

    reference_date = valid_dates.max() + pd.Timedelta(days=1)

    # RFM metrics
    customers["recency_days"] = (
        reference_date - customers["last_purchase"]
    ).dt.days

    customers["frequency"] = customers["transaction_count"].fillna(0)
    customers["monetary"] = customers["total_revenue"].fillna(0)

    # Initialize scores. Customers without purchases receive zero.
    for column in ["R_score", "F_score", "M_score"]:
        customers[column] = 0

    purchased = customers["frequency"] > 0

    # Percentile-based scoring avoids qcut duplicate-value errors.
    customers.loc[purchased, "R_score"] = (
        customers.loc[purchased, "recency_days"]
        .rank(method="average", ascending=False, pct=True)
        .mul(5).apply(lambda x: min(5, max(1, int(__import__("math").ceil(x))))
        ).astype(int)
    )

    customers.loc[purchased, "F_score"] = (
        customers.loc[purchased, "frequency"]
        .rank(method="average", ascending=True, pct=True)
        .mul(5).apply(lambda x: min(5, max(1, int(__import__("math").ceil(x))))
        ).astype(int)
    )

    customers.loc[purchased, "M_score"] = (
        customers.loc[purchased, "monetary"]
        .rank(method="average", ascending=True, pct=True)
        .mul(5).apply(lambda x: min(5, max(1, int(__import__("math").ceil(x))))
        ).astype(int)
    )

    # Assign business-friendly segments.
    conditions = [
        ~purchased,
        purchased & (customers["R_score"] >= 4)
                  & (customers["F_score"] >= 4)
                  & (customers["M_score"] >= 4),
        purchased & (customers["F_score"] >= 4),
        purchased & (customers["R_score"] >= 4)
                  & (customers["F_score"] >= 2),
        purchased & (customers["R_score"] >= 4)
                  & (customers["F_score"] <= 1),
        purchased & (customers["R_score"] <= 2)
                  & (customers["F_score"] >= 3),
        purchased & (customers["R_score"] <= 2)
                  & (customers["F_score"] <= 2),
    ]

    labels = [
        "Never Purchased",
        "Champions",
        "Loyal Customers",
        "Potential Loyalists",
        "New Customers",
        "At Risk",
        "Hibernating",
    ]

    customers["segment"] = pd.Series(
        "Regular Customers",
        index=customers.index,
        dtype="object",
    )

    for condition, label in zip(conditions, labels):
        customers.loc[condition, "segment"] = label

    # Segment-level business summary.
    summary = (
        customers.groupby("segment")
        .agg(
            customer_count=("customer_id", "nunique"),
            total_revenue=("monetary", "sum"),
            average_revenue=("monetary", "mean"),
            average_frequency=("frequency", "mean"),
            average_review_score=("avg_review_score", "mean"),
            average_recency_days=("recency_days", "mean"),
        )
        .reset_index()
        .sort_values("customer_count", ascending=False)
    )

    summary["customer_percentage"] = (
        summary["customer_count"] / len(customers) * 100
    ).round(2)

    return {
        "customers": customers,
        "summary": summary,
        "reference_date": reference_date,
    }
