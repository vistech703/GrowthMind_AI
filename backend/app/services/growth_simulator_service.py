from app.services.growth_analytics_service import load_growth_data


def _project_revenue(
    baseline_revenue: float,
    customer_growth_pct: float,
    retention_improvement_pct: float,
    aov_increase_pct: float,
) -> float:
    customer_factor = 1 + customer_growth_pct / 100
    retention_factor = 1 + retention_improvement_pct / 100
    aov_factor = 1 + aov_increase_pct / 100

    return (
        baseline_revenue
        * customer_factor
        * retention_factor
        * aov_factor
    )


def run_growth_simulation(
    customer_growth_pct: float = 10,
    retention_improvement_pct: float = 5,
    aov_increase_pct: float = 10,
):
    data = load_growth_data()

    transactions = data["transactions"]
    customers = data["customers"]

    if transactions.empty:
        raise ValueError("No transaction data available for simulation.")

    baseline_revenue = float(transactions["order_value"].sum())
    total_orders = int(transactions["transaction_id"].nunique())
    total_customers = int(customers["customer_id"].nunique())

    baseline_aov = (
        baseline_revenue / total_orders if total_orders else 0
    )

    # Actual historical repeat-purchase analysis
    customer_order_counts = (
        transactions.groupby("customer_id")["transaction_id"]
        .nunique()
    )

    purchasing_customers = int(customer_order_counts.shape[0])
    repeat_customers = int((customer_order_counts >= 2).sum())

    repeat_purchase_rate = (
        repeat_customers / purchasing_customers * 100
        if purchasing_customers else 0
    )

    average_orders_per_customer = (
        total_orders / purchasing_customers
        if purchasing_customers else 0
    )

    # Base scenario: exact values supplied by the user
    base_revenue = _project_revenue(
        baseline_revenue,
        customer_growth_pct,
        retention_improvement_pct,
        aov_increase_pct,
    )

    # Illustrative scenarios: +/- 5 percentage points per driver
    conservative_inputs = {
        "customer_growth_pct": max(-100, customer_growth_pct - 5),
        "retention_improvement_pct": max(-100, retention_improvement_pct - 5),
        "aov_increase_pct": max(-100, aov_increase_pct - 5),
    }

    optimistic_inputs = {
        "customer_growth_pct": min(500, customer_growth_pct + 5),
        "retention_improvement_pct": min(500, retention_improvement_pct + 5),
        "aov_increase_pct": min(500, aov_increase_pct + 5),
    }

    conservative_revenue = _project_revenue(
        baseline_revenue,
        **conservative_inputs,
    )

    optimistic_revenue = _project_revenue(
        baseline_revenue,
        **optimistic_inputs,
    )

    # Sensitivity: change one driver at a time, holding others at zero
    sensitivity = []

    sensitivity_drivers = [
        ("Customer Growth", customer_growth_pct, "customer_growth_pct"),
        ("Retention Improvement", retention_improvement_pct, "retention_improvement_pct"),
        ("AOV Increase", aov_increase_pct, "aov_increase_pct"),
    ]

    for label, value, driver in sensitivity_drivers:
        inputs = {
            "customer_growth_pct": 0,
            "retention_improvement_pct": 0,
            "aov_increase_pct": 0,
        }
        inputs[driver] = value

        isolated_revenue = _project_revenue(
            baseline_revenue,
            **inputs,
        )

        sensitivity.append({
            "driver": label,
            "input_change_pct": round(value, 2),
            "revenue_impact": round(
                isolated_revenue - baseline_revenue, 2
            ),
        })

    projected_customers = round(
        total_customers * (1 + customer_growth_pct / 100)
    )

    projected_aov = baseline_aov * (
        1 + aov_increase_pct / 100
    )

    return {
        "success": True,
        "simulation_type": "Historical data-based scenario estimate",

        "baseline": {
            "total_revenue": round(baseline_revenue, 2),
            "total_orders": total_orders,
            "total_customers": total_customers,
            "average_order_value": round(baseline_aov, 2),
            "purchasing_customers": purchasing_customers,
            "repeat_customers": repeat_customers,
            "historical_repeat_purchase_rate_pct": round(
                repeat_purchase_rate, 2
            ),
            "average_orders_per_purchasing_customer": round(
                average_orders_per_customer, 2
            ),
        },

        "inputs": {
            "customer_growth_pct": customer_growth_pct,
            "retention_improvement_pct": retention_improvement_pct,
            "aov_increase_pct": aov_increase_pct,
        },

        "projection": {
            "estimated_revenue": round(base_revenue, 2),
            "estimated_customers": projected_customers,
            "estimated_average_order_value": round(
                projected_aov, 2
            ),
            "revenue_increase": round(
                base_revenue - baseline_revenue, 2
            ),
            "revenue_growth_pct": round(
                (base_revenue / baseline_revenue - 1) * 100, 2
            ) if baseline_revenue else 0,
        },

        "scenario_comparison": {
            "method": "Illustrative +/- 5 percentage points per input",
            "scenarios": [
                {
                    "name": "Conservative",
                    "inputs": conservative_inputs,
                    "estimated_revenue": round(
                        conservative_revenue, 2
                    ),
                    "revenue_growth_pct": round(
                        (conservative_revenue / baseline_revenue - 1) * 100,
                        2,
                    ) if baseline_revenue else 0,
                },
                {
                    "name": "Base",
                    "inputs": {
                        "customer_growth_pct": customer_growth_pct,
                        "retention_improvement_pct": retention_improvement_pct,
                        "aov_increase_pct": aov_increase_pct,
                    },
                    "estimated_revenue": round(base_revenue, 2),
                    "revenue_growth_pct": round(
                        (base_revenue / baseline_revenue - 1) * 100,
                        2,
                    ) if baseline_revenue else 0,
                },
                {
                    "name": "Optimistic",
                    "inputs": optimistic_inputs,
                    "estimated_revenue": round(
                        optimistic_revenue, 2
                    ),
                    "revenue_growth_pct": round(
                        (optimistic_revenue / baseline_revenue - 1) * 100,
                        2,
                    ) if baseline_revenue else 0,
                },
            ],
        },

        "sensitivity_analysis": {
            "method": "One driver changes at a time; other drivers held at zero",
            "drivers": sensitivity,
        },

        "assumptions": [
            "Customer growth, retention improvement and AOV increase are scenario multipliers.",
            "Historical repeat-purchase rate measures customers with at least two transactions divided by purchasing customers.",
            "Repeat-purchase rate is a historical behavior metric, not a forward-looking retention forecast.",
            "Conservative and Optimistic scenarios adjust each input by 5 percentage points.",
            "Sensitivity analysis isolates one input at a time and does not represent causal impact.",
            "This is an estimate based on historical CSV data, not a guaranteed forecast.",
            "Profit is not estimated because verified cost and margin data have not been established.",
        ],
    }
