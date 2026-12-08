from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

FILES = [
    "customers.csv",
    "sessions.csv",
    "transactions.csv",
    "geo_data.csv",
    "marketing_campaigns.csv",
    "train.csv",
]

print("=" * 70)
print("GROWTHMIND AI - DATA SOURCE AUDIT")
print("=" * 70)

for filename in FILES:
    path = DATA / filename
    print(f"\n--- {filename} ---")

    if not path.exists():
        print("MISSING:", path)
        continue

    try:
        df = pd.read_csv(path, nrows=5)
        print("Sample shape:", df.shape)
        print("Columns:", list(df.columns))
        print(df.head(2).to_string(index=False))
    except Exception as exc:
        print("READ ERROR:", repr(exc))

print("\nAudit completed.")
