from pathlib import Path
from functools import lru_cache
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"

CHURN_SNAPSHOT = pd.Timestamp("2024-06-28")
PAGE_VIEW_FILL_VALUE = 6


@lru_cache(maxsize=1)
def load_source_data():
    """Load source CSV files once and reuse them."""

    files = {
        "customers": "customers.csv",
        "sessions": "sessions.csv",
        "transactions": "transactions.csv",
        "geo": "geo_data.csv",
        "campaigns": "marketing_campaigns.csv",
        "test": "test.csv",
    }

    data = {}

    for key, filename in files.items():
        path = DATA_DIR / filename

        if not path.exists():
            raise FileNotFoundError(f"Required data file not found: {path}")

        data[key] = pd.read_csv(path)

    data["customers"]["signup_date"] = pd.to_datetime(
        data["customers"]["signup_date"], errors="coerce"
    )
    data["sessions"]["session_timestamp"] = pd.to_datetime(
        data["sessions"]["session_timestamp"], errors="coerce"
    )
    data["transactions"]["transaction_timestamp"] = pd.to_datetime(
        data["transactions"]["transaction_timestamp"], errors="coerce"
    )

    return data


def _safe_divide(numerator, denominator):
    if denominator is None or pd.isna(denominator) or denominator == 0:
        return 0.0
    return float(numerator / denominator)


def _date_parts(value, prefix, output):
    if pd.isna(value):
        output[f"{prefix}_year"] = None
        output[f"{prefix}_month"] = None
        output[f"{prefix}_dayofweek"] = None
    else:
        value = pd.Timestamp(value)
        output[f"{prefix}_year"] = int(value.year)
        output[f"{prefix}_month"] = int(value.month)
        output[f"{prefix}_dayofweek"] = int(value.dayofweek)


def _tenure_band(days):
    if days <= 180:
        return "0-180_days"
    if days <= 365:
        return "181-365_days"
    if days <= 730:
        return "366-730_days"
    return "731+_days"


def _customer_record(customer_id, data):
    customers = data["customers"]
    match = customers.loc[customers["customer_id"] == customer_id]

    if match.empty:
        raise ValueError(f"Customer ID not found: {customer_id}")

    return match.iloc[0]


def _build_features(customer_id, data, reference_date, historical):
    customer = _customer_record(customer_id, data)

    sessions = data["sessions"]
    transactions = data["transactions"]

    if historical:
        sessions = sessions.loc[
            sessions["session_timestamp"].notna()
            & (sessions["session_timestamp"] <= CHURN_SNAPSHOT)
        ]
        transactions = transactions.loc[
            transactions["transaction_timestamp"].notna()
            & (transactions["transaction_timestamp"] <= CHURN_SNAPSHOT)
        ]

    customer_sessions = sessions.loc[
        sessions["customer_id"] == customer_id
    ].copy()

    customer_transactions = transactions.loc[
        transactions["customer_id"] == customer_id
    ].copy()

    # Session aggregates
    session_count = len(customer_sessions)

    if session_count:
        durations = pd.to_numeric(
            customer_sessions["session_duration"], errors="coerce"
        )
        pages = pd.to_numeric(
            customer_sessions["pages_viewed"], errors="coerce"
        ).fillna(PAGE_VIEW_FILL_VALUE)
        carts = pd.to_numeric(
            customer_sessions["cart_additions"], errors="coerce"
        ).fillna(0)
        bounces = pd.to_numeric(
            customer_sessions["bounce_flag"], errors="coerce"
        ).fillna(0)

        total_duration = float(durations.fillna(0).sum())
        average_duration = float(durations.mean()) if durations.notna().any() else 0.0
        total_pages = float(pages.sum())
        average_pages = float(pages.mean())
        total_carts = float(carts.sum())
        average_carts = float(carts.mean())
        bounce_rate = float(bounces.mean())

        session_geo_region_count = int(
            customer_sessions["geo_ip_region"].nunique()
        )
        campaign_sessions = customer_sessions.loc[
            customer_sessions["campaign_id"].notna()
        ]
        campaign_session_count = len(campaign_sessions)
        unique_campaigns_seen = int(
            campaign_sessions["campaign_id"].nunique()
        )

        campaign_types = campaign_sessions.merge(
            data["campaigns"][["campaign_id", "campaign_type"]],
            on="campaign_id",
            how="left",
        )
        unique_campaign_types_seen = int(
            campaign_types["campaign_type"].nunique()
        )

        geo_sessions = customer_sessions.merge(
            data["geo"],
            on="geo_ip_region",
            how="left",
        )
        average_income = pd.to_numeric(
            geo_sessions["average_income"], errors="coerce"
        ).mean()
        average_urban_ratio = pd.to_numeric(
            geo_sessions["urban_ratio"], errors="coerce"
        ).mean()
        average_internet_penetration = pd.to_numeric(
            geo_sessions["internet_penetration"], errors="coerce"
        ).mean()
    else:
        total_duration = average_duration = 0.0
        total_pages = average_pages = 0.0
        total_carts = average_carts = 0.0
        bounce_rate = 0.0
        session_geo_region_count = 0
        campaign_session_count = 0
        unique_campaigns_seen = 0
        unique_campaign_types_seen = 0
        average_income = None
        average_urban_ratio = None
        average_internet_penetration = None

    # Transaction aggregates
    transaction_count = len(customer_transactions)

    if transaction_count:
        order_values = pd.to_numeric(
            customer_transactions["order_value"], errors="coerce"
        ).fillna(0)
        items = pd.to_numeric(
            customer_transactions["items_count"], errors="coerce"
        ).fillna(0)
        discounts = pd.to_numeric(
            customer_transactions["discount_applied"], errors="coerce"
        ).fillna(0)
        high_value = pd.to_numeric(
            customer_transactions["high_value_flag"], errors="coerce"
        ).fillna(0)

        total_order_value = float(order_values.sum())
        average_order_value = float(order_values.mean())
        total_items = float(items.sum())
        average_items = float(items.mean())
        discount_rate = float(discounts.mean())
        high_value_rate = float(high_value.mean())
    else:
        total_order_value = 0.0
        average_order_value = 0.0
        total_items = 0.0
        average_items = 0.0
        discount_rate = 0.0
        high_value_rate = 0.0

    # Customer-level attributes
    signup_date = customer["signup_date"]
    tenure_days = (
        max(0, (reference_date - signup_date).days)
        if pd.notna(signup_date) else 0
    )

    credit_limit = pd.to_numeric(
        pd.Series([customer.get("credit_limit")]), errors="coerce"
    ).iloc[0]
    loyalty_score = pd.to_numeric(
        pd.Series([customer.get("loyalty_score")]), errors="coerce"
    ).iloc[0]

    # Most recent historical activity
    last_session = (
        customer_sessions["session_timestamp"].max()
        if session_count else pd.NaT
    )
    last_transaction = (
        customer_transactions["transaction_timestamp"].max()
        if transaction_count else pd.NaT
    )

    activity_dates = [
        value for value in (last_session, last_transaction)
        if pd.notna(value)
    ]
    last_activity = max(activity_dates) if activity_dates else pd.NaT

    recency_days = (
        (CHURN_SNAPSHOT - last_activity).days
        if pd.notna(last_activity) else None
    )

    features = {
        "age": customer.get("age"),
        "country_code": customer.get("country_code"),
        "region": customer.get("region"),
        "customer_tenure_days": tenure_days,
        "customer_tenure_band": _tenure_band(tenure_days),
        "loyalty_score": loyalty_score,
        "email_open_rate": customer.get("email_open_rate"),
        "discount_usage_rate": customer.get("discount_usage_rate"),
        "avg_review_score": customer.get("avg_review_score"),
        "customer_tier": customer.get("customer_tier"),
        "credit_limit": credit_limit,

        "session_count": session_count,
        "average_session_duration": average_duration,
        "total_session_duration": total_duration,
        "average_pages_viewed": average_pages,
        "total_pages_viewed": total_pages,
        "average_cart_additions": average_carts,
        "total_cart_additions": total_carts,
        "bounce_rate": bounce_rate,
        "cart_addition_rate": _safe_divide(total_carts, session_count),
        "pages_per_session": _safe_divide(total_pages, session_count),

        "transaction_count": transaction_count,
        "total_order_value": total_order_value,
        "average_order_value": average_order_value,
        "total_items": total_items,
        "average_items": average_items,
        "discount_rate": discount_rate,
        "high_value_transaction_rate": high_value_rate,
        "value_per_transaction": _safe_divide(
            total_order_value, transaction_count
        ),
        "items_per_transaction": _safe_divide(total_items, transaction_count),
        "loyalty_value_interaction": (
            float(loyalty_score) * total_order_value
            if pd.notna(loyalty_score) else None
        ),
        "order_value_credit_limit_ratio": _safe_divide(
            total_order_value, credit_limit
        ),
        "session_geo_region_count": session_geo_region_count,
        "average_income": average_income,
        "average_urban_ratio": average_urban_ratio,
        "average_internet_penetration": average_internet_penetration,
        "unique_campaigns_seen": unique_campaigns_seen,
        "campaign_session_count": campaign_session_count,
        "unique_campaign_types_seen": unique_campaign_types_seen,
    }

    if historical:
        test_ids = set(data["test"]["customer_id"].dropna().tolist())
        features["is_test_customer"] = int(customer_id in test_ids)

        # Snapshot-bounded aggregates are used for historical model inputs.
        features.update({
            "historical_session_count": session_count,
            "historical_avg_session_duration": average_duration,
            "historical_total_pages": total_pages,
            "historical_avg_pages": average_pages,
            "historical_total_cart_additions": total_carts,
            "historical_avg_cart_additions": average_carts,
            "historical_bounce_rate": bounce_rate,
            "historical_transaction_count": transaction_count,
            "historical_total_order_value": total_order_value,
            "historical_avg_order_value": average_order_value,
            "historical_total_items": total_items,
            "historical_avg_items": average_items,
            "historical_discount_rate": discount_rate,
            "historical_high_value_rate": high_value_rate,
            "historical_recency_days": recency_days,
        })

        _date_parts(signup_date, "signup_date", features)
        _date_parts(last_session, "historical_last_session", features)
        _date_parts(last_transaction, "historical_last_transaction", features)
        _date_parts(last_activity, "historical_last_activity", features)

    else:
        _date_parts(signup_date, "signup", features)

    return features


def build_purchase_features(customer_id):
    """Build the 42 raw features required by the purchase model."""
    data = load_source_data()

    event_dates = pd.concat([
        data["sessions"]["session_timestamp"],
        data["transactions"]["transaction_timestamp"],
    ]).dropna()

    reference_date = (
        event_dates.max().normalize()
        if not event_dates.empty
        else pd.Timestamp.today().normalize()
    )

    features = _build_features(
        customer_id=customer_id,
        data=data,
        reference_date=reference_date,
        historical=False,
    )

    return features


def build_churn_features(customer_id):
    """Build the 67 raw features using activity up to the churn snapshot."""
    data = load_source_data()

    features = _build_features(
        customer_id=customer_id,
        data=data,
        reference_date=CHURN_SNAPSHOT,
        historical=True,
    )

    return features
