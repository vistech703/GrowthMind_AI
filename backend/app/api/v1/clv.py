from functools import lru_cache

import pandas as pd
from fastapi import APIRouter, HTTPException, Query

from app.api.v1.customers import load_customers, load_transactions

router = APIRouter(prefix="/clv", tags=["Customer Lifetime Value"])


@lru_cache(maxsize=1)
def load_clv_data():
    customers = load_customers().copy()
    transactions = load_transactions().copy()

    purchase_summary = (
        transactions.dropna(subset=["customer_id"])
        .groupby("customer_id")
        .agg(
            total_orders=("transaction_id", "count"),
            total_spent=("order_value", "sum"),
            average_order_value=("order_value", "mean"),
            first_purchase=("transaction_timestamp", "min"),
            last_purchase=("transaction_timestamp", "max"),
        )
        .reset_index()
    )

    result = customers.merge(
        purchase_summary,
        on="customer_id",
        how="left",
    )

    result["total_orders"] = result["total_orders"].fillna(0).astype(int)
    result["total_spent"] = result["total_spent"].fillna(0.0)
    result["average_order_value"] = (
        result["average_order_value"].fillna(0.0)
    )

    result["historical_clv"] = result["total_spent"]

    for column in ["first_purchase", "last_purchase"]:
        result[column] = pd.to_datetime(result[column], errors="coerce")
        result[column] = result[column].dt.strftime("%Y-%m-%d")
        result[column] = result[column].where(result[column].notna(), None)

    return result.sort_values(
        "historical_clv",
        ascending=False,
    ).reset_index(drop=True)


@router.get("/analytics")
def get_clv_analytics(
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    search: str = Query(default=""),
):
    try:
        data = load_clv_data()

        active = data[data["total_orders"] > 0]
        repeat = data[data["total_orders"] > 1]
        one_time = data[data["total_orders"] == 1]

        total_customers = len(data)
        total_orders = int(data["total_orders"].sum())
        total_revenue = float(data["total_spent"].sum())

        summary = {
            "total_customers": total_customers,
            "active_customers": len(active),
            "non_purchasing_customers": total_customers - len(active),
            "total_orders": total_orders,
            "total_revenue": round(total_revenue, 2),
            "average_clv_all_customers": round(
                float(data["historical_clv"].mean()), 2
            ),
            "average_clv_purchasing_customers": round(
                float(active["historical_clv"].mean()), 2
            ) if not active.empty else 0.0,
            "average_order_value": round(
                total_revenue / total_orders, 2
            ) if total_orders else 0.0,
            "repeat_customers": len(repeat),
            "one_time_customers": len(one_time),
        }

        filtered = data

        query = search.strip()
        if query:
            filtered = filtered[
                filtered["customer_id"].astype("Int64")
                .astype(str)
                .str.contains(query, regex=False)
            ]

        total_filtered = len(filtered)
        page = filtered.iloc[offset:offset + limit]

        columns = [
            "customer_id",
            "customer_tier",
            "country_code",
            "region",
            "total_orders",
            "total_spent",
            "average_order_value",
            "historical_clv",
            "first_purchase",
            "last_purchase",
        ]

        records = page[columns].to_dict(orient="records")

        for record in records:
            for key, value in record.items():
                if pd.isna(value):
                    record[key] = None
                elif hasattr(value, "item"):
                    record[key] = value.item()

        return {
            "status": "success",
            "summary": summary,
            "total_filtered": total_filtered,
            "limit": limit,
            "offset": offset,
            "customers": records,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not calculate customer lifetime value: {exc}",
        ) from exc
