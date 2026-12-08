from functools import lru_cache
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"


@lru_cache(maxsize=1)
def get_dashboard_summary() -> dict:
    customers_path = DATA_DIR / "customers.csv"
    transactions_path = DATA_DIR / "transactions.csv"
    train_path = DATA_DIR / "train.csv"

    for path in (customers_path, transactions_path, train_path):
        if not path.exists():
            raise FileNotFoundError(f"Required dashboard data not found: {path}")

    customers = pd.read_csv(
        customers_path,
        usecols=["customer_id", "customer_tier"],
    )

    transactions = pd.read_csv(
        transactions_path,
        usecols=[
            "transaction_id",
            "transaction_timestamp",
            "order_value",
        ],
    )

    train = pd.read_csv(train_path, usecols=["target"])

    transactions["order_value"] = pd.to_numeric(
        transactions["order_value"]
        .astype(str)
        .str.replace(r"[$,]", "", regex=True),
        errors="coerce",
    )

    transactions["transaction_timestamp"] = pd.to_datetime(
        transactions["transaction_timestamp"],
        errors="coerce",
    )

    total_revenue = float(transactions["order_value"].sum())
    monthly = (
        transactions.dropna(subset=["transaction_timestamp"])
        .assign(
            month=lambda df: (
                df["transaction_timestamp"].dt.to_period("M").astype(str)
            )
        )
        .groupby("month", as_index=False)["order_value"]
        .sum()
        .sort_values("month")
        .tail(7)
    )

    tiers = (
        customers["customer_tier"]
        .value_counts(dropna=False)
        .rename_axis("name")
        .reset_index(name="customers")
    )

    return {
        "project": "GrowthMind AI",
        "status": "success",
        "message": "Dashboard metrics loaded from project CSV data",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "kpis": {
            "total_customers": int(customers["customer_id"].nunique()),
            "total_transactions": int(
                transactions["transaction_id"].nunique()
            ),
            "total_revenue": round(total_revenue, 2),
            "historical_purchase_rate": round(
                float(train["target"].mean()) * 100, 2
            ),
            "labeled_customers": int(len(train)),
        },
        "customer_tiers": [
            {
                "name": str(row["name"]),
                "customers": int(row["customers"]),
            }
            for _, row in tiers.iterrows()
        ],
        "monthly_revenue": [
            {
                "month": str(row["month"]),
                "revenue": round(float(row["order_value"]), 2),
            }
            for _, row in monthly.iterrows()
        ],
        "modules": [
            "Customer 360",
            "Purchase Prediction",
            "Churn Prediction",
            "Customer Lifetime Value",
            "Revenue Forecasting",
            "Marketing Analytics",
            "AI Agents",
        ],
    }


def refresh_dashboard_summary() -> dict:
    get_dashboard_summary.cache_clear()
    return get_dashboard_summary()
