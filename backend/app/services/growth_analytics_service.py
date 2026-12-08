from functools import lru_cache
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"


def clean_money(series):
    """Convert values such as '$20.39' and '$1,200' into numbers."""
    cleaned = (
        series.astype("string")
        .str.replace(r"[$,\s]", "", regex=True)
    )
    return pd.to_numeric(cleaned, errors="coerce")


def clean_boolean(series):
    """Normalize TRUE/FALSE, Yes/No and 1/0 values."""
    normalized = series.astype("string").str.strip().str.lower()

    mapping = {
        "true": 1, "yes": 1, "1": 1, "y": 1,
        "false": 0, "no": 0, "0": 0, "n": 0,
    }

    return pd.to_numeric(
        normalized.map(mapping),
        errors="coerce",
    )


@lru_cache(maxsize=1)
def load_growth_data():
    """Load and clean CSV data for the new GrowthMind AI features."""

    required_files = [
        "customers.csv",
        "transactions.csv",
        "sessions.csv",
        "marketing_campaigns.csv",
    ]

    for filename in required_files:
        path = DATA_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Required data file not found: {path}")

    customers = pd.read_csv(
        DATA_DIR / "customers.csv",
        usecols=[
            "customer_id", "age", "country_code", "region",
            "signup_date", "loyalty_score", "email_open_rate",
            "discount_usage_rate", "avg_review_score",
            "customer_tier", "credit_limit",
        ],
    )

    transactions = pd.read_csv(
        DATA_DIR / "transactions.csv",
        usecols=[
            "transaction_id", "customer_id",
            "transaction_timestamp", "order_value",
            "items_count", "discount_applied", "high_value_flag",
        ],
    )

    sessions = pd.read_csv(
        DATA_DIR / "sessions.csv",
        usecols=[
            "session_id", "customer_id", "session_timestamp",
            "session_duration", "pages_viewed",
            "cart_additions", "bounce_flag",
        ],
    )

    campaigns = pd.read_csv(DATA_DIR / "marketing_campaigns.csv")

    # Customer cleaning
    customers["age"] = pd.to_numeric(customers["age"], errors="coerce")
    customers["credit_limit"] = clean_money(customers["credit_limit"])
    customers["signup_date"] = pd.to_datetime(
        customers["signup_date"], errors="coerce"
    )

    customers["email_open_rate"] = pd.to_numeric(
        customers["email_open_rate"], errors="coerce"
    )
    customers["email_open_rate"] = customers["email_open_rate"].fillna(
        customers["email_open_rate"].median()
    )

    customers["loyalty_score"] = pd.to_numeric(
        customers["loyalty_score"], errors="coerce"
    )
    customers["discount_usage_rate"] = pd.to_numeric(
        customers["discount_usage_rate"], errors="coerce"
    )
    customers["avg_review_score"] = pd.to_numeric(
        customers["avg_review_score"], errors="coerce"
    )

    # Transaction cleaning
    transactions["order_value"] = clean_money(transactions["order_value"])
    transactions["items_count"] = pd.to_numeric(
        transactions["items_count"], errors="coerce"
    )
    transactions["discount_applied"] = clean_boolean(
        transactions["discount_applied"]
    )
    transactions["high_value_flag"] = clean_boolean(
        transactions["high_value_flag"]
    )
    transactions["transaction_timestamp"] = pd.to_datetime(
        transactions["transaction_timestamp"], errors="coerce"
    )

    transactions = transactions.dropna(
        subset=["customer_id", "order_value"]
    )

    # Session cleaning
    sessions["session_timestamp"] = pd.to_datetime(
        sessions["session_timestamp"], errors="coerce"
    )
    sessions["session_duration"] = pd.to_numeric(
        sessions["session_duration"], errors="coerce"
    )
    sessions["pages_viewed"] = pd.to_numeric(
        sessions["pages_viewed"], errors="coerce"
    )
    sessions["cart_additions"] = pd.to_numeric(
        sessions["cart_additions"], errors="coerce"
    )
    sessions["bounce_flag"] = clean_boolean(sessions["bounce_flag"])

    sessions["pages_viewed"] = sessions["pages_viewed"].fillna(
        sessions["pages_viewed"].median()
    )
    sessions["session_duration"] = sessions["session_duration"].fillna(
        sessions["session_duration"].median()
    )
    sessions["cart_additions"] = sessions["cart_additions"].fillna(0)
    sessions["bounce_flag"] = sessions["bounce_flag"].fillna(0)

    # Customer-level transaction aggregates
    transaction_summary = (
        transactions.groupby("customer_id")
        .agg(
            transaction_count=("transaction_id", "nunique"),
            total_revenue=("order_value", "sum"),
            average_order_value=("order_value", "mean"),
            total_items=("items_count", "sum"),
            discount_rate=("discount_applied", "mean"),
            high_value_rate=("high_value_flag", "mean"),
            last_purchase=("transaction_timestamp", "max"),
        )
        .reset_index()
    )

    # Customer-level session aggregates
    session_summary = (
        sessions.groupby("customer_id")
        .agg(
            session_count=("session_id", "nunique"),
            average_session_duration=("session_duration", "mean"),
            total_pages_viewed=("pages_viewed", "sum"),
            average_pages_viewed=("pages_viewed", "mean"),
            total_cart_additions=("cart_additions", "sum"),
            bounce_rate=("bounce_flag", "mean"),
        )
        .reset_index()
    )

    # Combined customer analytics table
    customer_analytics = (
        customers
        .merge(transaction_summary, on="customer_id", how="left")
        .merge(session_summary, on="customer_id", how="left")
    )

    count_columns = [
        "transaction_count", "total_items", "session_count",
        "total_pages_viewed", "total_cart_additions",
    ]

    rate_columns = [
        "discount_rate", "high_value_rate", "bounce_rate",
    ]

    metric_columns = [
        "total_revenue", "average_order_value",
        "average_session_duration", "average_pages_viewed",
    ]

    for column in count_columns + rate_columns + metric_columns:
        customer_analytics[column] = customer_analytics[column].fillna(0)

    # Campaign budget cleaning
    campaigns["campaign_budget"] = clean_money(
        campaigns["campaign_budget"]
    )

    return {
        "customers": customers,
        "transactions": transactions,
        "sessions": sessions,
        "campaigns": campaigns,
        "customer_analytics": customer_analytics,
    }


def refresh_growth_data():
    """Clear cached data so the next request reloads the CSV files."""
    load_growth_data.cache_clear()
    return load_growth_data()
