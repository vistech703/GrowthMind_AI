from pathlib import Path

ROOTS = [
    Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction"),
    Path(r"D:\GrowthMind-AI-New"),
]

TERMS = [
    "customer_tenure_days",
    "loyalty_value_interaction",
    "order_value_credit_limit_ratio",
    "session_geo_region_count",
    "unique_campaign_types_seen",
    "classification_threshold",
    "purchase_prediction_preprocessor",
]

SKIP_DIRS = {
    ".git", ".venv", ".venv_run", "node_modules",
    "__pycache__", "dist", "build"
}

print("=" * 72)
print("SEARCHING EXISTING FEATURE ENGINEERING AND TRAINING CODE")
print("=" * 72)

found = 0

for root in ROOTS:
    print(f"\nPROJECT: {root}")

    if not root.exists():
        print("Folder not found; skipping.")
        continue

    for path in root.rglob("*"):
        if not path.is_file():
            continue

        if any(part in SKIP_DIRS for part in path.parts):
            continue

        if path.suffix.lower() not in {".py", ".ipynb"}:
            continue

        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        matched = [term for term in TERMS if term in content]
        if matched:
            found += 1
            print(f"\nFILE: {path}")
            print("MATCHES:", ", ".join(matched))

            lines = content.splitlines()
            shown = 0
            for i, line in enumerate(lines):
                if any(term in line for term in matched):
                    start = max(0, i - 2)
                    end = min(len(lines), i + 3)
                    print(f"\n  Around line {i + 1}:")
                    for j in range(start, end):
                        print(f"  {j + 1}: {lines[j][:220]}")
                    shown += 1
                    if shown >= 4:
                        print("  ... more matches omitted")
                        break

print(f"\nSearch finished. Files with matches: {found}")
