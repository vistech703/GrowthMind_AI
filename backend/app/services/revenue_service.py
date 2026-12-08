from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
TRANSACTIONS_PATH = PROJECT_ROOT / "data" / "transactions.csv"

TRAINING_END = pd.Timestamp("2024-08-31")
FORECAST_PERIODS = 6


def get_revenue_forecast():
    if not TRANSACTIONS_PATH.exists():
        raise FileNotFoundError(f"Transactions dataset not found: {TRANSACTIONS_PATH}")

    df = pd.read_csv(TRANSACTIONS_PATH, usecols=[
        "transaction_timestamp", "order_value"
    ])

    df["transaction_timestamp"] = pd.to_datetime(
        df["transaction_timestamp"], errors="coerce"
    )
    df["order_value"] = pd.to_numeric(
        df["order_value"].astype(str).str.replace("$", "", regex=False)
          .str.replace(",", "", regex=False),
        errors="coerce",
    )

    df = df.dropna(subset=["transaction_timestamp", "order_value"])
    df = df[df["transaction_timestamp"] <= TRAINING_END]

    if df.empty:
        raise ValueError("No valid transactions available through August 2024.")

    df["month"] = df["transaction_timestamp"].dt.to_period("M")
    monthly = df.groupby("month")["order_value"].sum().sort_index()

    # Use a continuous monthly series for seasonal-naive forecasting.
    full_index = pd.period_range(monthly.index.min(), TRAINING_END.to_period("M"), freq="M")
    monthly = monthly.reindex(full_index, fill_value=0)

    forecast_rows = []
    for period in pd.period_range("2024-09", periods=FORECAST_PERIODS, freq="M"):
        previous_year_period = period - 12
        if previous_year_period not in monthly.index:
            raise ValueError(
                f"Cannot create seasonal-naive forecast for {period}: "
                f"missing value for {previous_year_period}."
            )
        forecast_rows.append({
            "month": str(period),
            "forecast_revenue": round(float(monthly.loc[previous_year_period]), 2),
            "method": "Seasonal-Naive",
        })

    history = [
        {"month": str(period), "actual_revenue": round(float(value), 2)}
        for period, value in monthly.tail(12).items()
    ]

    return {
        "status": "success",
        "project": "GrowthMind AI",
        "task": "Monthly Revenue Forecasting",
        "selected_method": "Seasonal-Naive",
        "training_end": "2024-08",
        "forecast_horizon_months": FORECAST_PERIODS,
        "currency": "USD",
        "historical_months": history,
        "forecast": forecast_rows,
        "caveat": (
            "Historical-data forecast only. Forecast dates are based on the "
            "original dataset and are not current-date predictions."
        ),
    }
