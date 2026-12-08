from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CAMPAIGNS_PATH = PROJECT_ROOT / "data" / "marketing_campaigns.csv"


def get_marketing_analytics() -> dict:
    if not CAMPAIGNS_PATH.exists():
        raise FileNotFoundError(f"Campaign data not found: {CAMPAIGNS_PATH}")

    df = pd.read_csv(CAMPAIGNS_PATH)

    required = {
        "campaign_id", "campaign_type", "campaign_budget",
        "region_target", "start_date", "end_date",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing campaign columns: {sorted(missing)}")

    df["campaign_budget"] = pd.to_numeric(
        df["campaign_budget"].astype(str).str.replace(r"[$,\s]", "", regex=True),
        errors="coerce",
    )
    df["start_date"] = pd.to_datetime(df["start_date"], errors="coerce")
    df["end_date"] = pd.to_datetime(df["end_date"], errors="coerce")
    df["campaign_type"] = df["campaign_type"].fillna("Unknown").astype(str)
    df["region_target"] = df["region_target"].fillna("Unknown").astype(str)

    df["duration_days"] = (df["end_date"] - df["start_date"]).dt.days

    type_summary = (
        df.groupby("campaign_type")
        .agg(
            campaigns=("campaign_id", "nunique"),
            total_budget=("campaign_budget", "sum"),
            average_budget=("campaign_budget", "mean"),
        )
        .reset_index()
        .sort_values("total_budget", ascending=False)
    )

    region_summary = (
        df.groupby("region_target")
        .agg(
            campaigns=("campaign_id", "nunique"),
            total_budget=("campaign_budget", "sum"),
        )
        .reset_index()
        .sort_values("total_budget", ascending=False)
        .head(10)
    )

    campaign_rows = []
    for _, row in df.sort_values("campaign_id").iterrows():
        duration = row["duration_days"]
        campaign_rows.append({
            "campaign_id": str(row["campaign_id"]),
            "campaign_type": row["campaign_type"],
            "campaign_budget": (
                round(float(row["campaign_budget"]), 2)
                if pd.notna(row["campaign_budget"]) else None
            ),
            "region_target": row["region_target"],
            "start_date": (
                row["start_date"].strftime("%Y-%m-%d")
                if pd.notna(row["start_date"]) else None
            ),
            "end_date": (
                row["end_date"].strftime("%Y-%m-%d")
                if pd.notna(row["end_date"]) else None
            ),
            "duration_days": (
                int(duration) + 1
                if pd.notna(duration) and duration >= 0 else None
            ),
        })

    valid_budgets = df["campaign_budget"].dropna()

    return {
        "status": "success",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "data_source": "data/marketing_campaigns.csv",
        "data_limitations": [
            "Campaign data has no impressions, clicks, conversions, or attributed revenue.",
            "ROI and conversion rates cannot be calculated from the available campaign file.",
            "The source file does not specify the budget currency.",
        ],
        "kpis": {
            "total_campaigns": int(df["campaign_id"].nunique()),
            "total_budget": round(float(valid_budgets.sum()), 2),
            "average_budget": round(float(valid_budgets.mean()), 2) if len(valid_budgets) else 0,
            "campaign_types": int(df["campaign_type"].nunique()),
            "target_regions": int(df["region_target"].nunique()),
            "budget_records_missing": int(df["campaign_budget"].isna().sum()),
        },
        "campaign_type_summary": [
            {
                "campaign_type": row["campaign_type"],
                "campaigns": int(row["campaigns"]),
                "total_budget": round(float(row["total_budget"]), 2),
                "average_budget": round(float(row["average_budget"]), 2),
            }
            for _, row in type_summary.iterrows()
        ],
        "region_summary": [
            {
                "region": row["region_target"],
                "campaigns": int(row["campaigns"]),
                "total_budget": round(float(row["total_budget"]), 2),
            }
            for _, row in region_summary.iterrows()
        ],
        "campaigns": campaign_rows,
    }
