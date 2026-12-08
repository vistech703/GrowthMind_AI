from functools import lru_cache
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/customers", tags=["Customer 360"])

PROJECT_ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = PROJECT_ROOT / "data"


@lru_cache(maxsize=1)
def load_customers():
    path = DATA_DIR / "customers.csv"
    if not path.exists():
        raise FileNotFoundError(f"Customer data not found: {path}")

    df = pd.read_csv(path)
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce")
    df["credit_limit"] = pd.to_numeric(
        df["credit_limit"].astype(str).str.replace(r"[$,]", "", regex=True),
        errors="coerce",
    )
    return df


@lru_cache(maxsize=1)
def load_transactions():
    path = DATA_DIR / "transactions.csv"
    if not path.exists():
        raise FileNotFoundError(f"Transaction data not found: {path}")

    df = pd.read_csv(path)
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce")
    df["order_value"] = pd.to_numeric(
        df["order_value"].astype(str).str.replace(r"[$,]", "", regex=True),
        errors="coerce",
    )
    df["items_count"] = pd.to_numeric(df["items_count"], errors="coerce")
    df["transaction_timestamp"] = pd.to_datetime(
        df["transaction_timestamp"], errors="coerce"
    )
    return df


def clean_value(value):
    if pd.isna(value):
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if hasattr(value, "item"):
        return value.item()
    return value


@router.get("/list")
def list_customer_ids(limit: int = 100, offset: int = 0, search: str = ""):
    try:
        customers = load_customers()

        ids = (
            customers["customer_id"]
            .dropna()
            .astype("int64")
            .drop_duplicates()
            .sort_values()
        )

        total = int(len(ids))
        query = search.strip()

        if query:
            ids = ids[ids.astype(str).str.contains(query, regex=False)]

        filtered_total = int(len(ids))
        safe_limit = max(1, min(limit, 5000))
        safe_offset = max(0, offset)

        page_ids = ids.iloc[safe_offset:safe_offset + safe_limit].tolist()

        return {
            "status": "success",
            "total_customers": total,
            "filtered_customers": filtered_total,
            "limit": safe_limit,
            "offset": safe_offset,
            "customer_ids": page_ids,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not load customer IDs: {exc}",
        ) from exc

@router.get("/{customer_id}")
def get_customer_360(customer_id: int):
    try:
        customers = load_customers()
        transactions = load_transactions()

        matched = customers[customers["customer_id"] == customer_id]

        if matched.empty:
            raise HTTPException(
                status_code=404,
                detail=f"Customer ID {customer_id} was not found.",
            )

        customer = matched.iloc[0]
        customer_transactions = transactions[
            transactions["customer_id"] == customer_id
        ].copy()

        customer_transactions = customer_transactions.sort_values(
            "transaction_timestamp", ascending=False, na_position="last"
        )

        order_values = customer_transactions["order_value"].dropna()
        item_values = customer_transactions["items_count"].dropna()

        total_orders = len(customer_transactions)
        total_spent = float(order_values.sum()) if not order_values.empty else 0.0
        average_order_value = (
            float(order_values.mean()) if not order_values.empty else 0.0
        )

        latest_purchase = None
        valid_dates = customer_transactions["transaction_timestamp"].dropna()
        if not valid_dates.empty:
            latest_purchase = valid_dates.max().isoformat()

        profile_columns = [
            "customer_id", "age", "country_code", "region", "signup_date",
            "loyalty_score", "email_open_rate", "discount_usage_rate",
            "avg_review_score", "referral_code", "customer_tier", "credit_limit",
        ]

        profile = {
            column: clean_value(customer[column])
            for column in profile_columns
            if column in customer.index
        }

        recent_transactions = []
        for _, row in customer_transactions.head(10).iterrows():
            recent_transactions.append({
                "transaction_id": clean_value(row.get("transaction_id")),
                "transaction_timestamp": clean_value(
                    row.get("transaction_timestamp")
                ),
                "order_value": clean_value(row.get("order_value")),
                "items_count": clean_value(row.get("items_count")),
                "payment_method": clean_value(row.get("payment_method")),
                "discount_applied": clean_value(row.get("discount_applied")),
                "shipping_speed": clean_value(row.get("shipping_speed")),
                "high_value_flag": clean_value(row.get("high_value_flag")),
            })

        return {
            "status": "success",
            "customer": profile,
            "purchase_summary": {
                "total_orders": total_orders,
                "total_spent": round(total_spent, 2),
                "average_order_value": round(average_order_value, 2),
                "total_items": (
                    int(item_values.sum()) if not item_values.empty else 0
                ),
                "latest_purchase": latest_purchase,
            },
            "recent_transactions": recent_transactions,
        }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not load Customer 360 data: {exc}",
        ) from exc


