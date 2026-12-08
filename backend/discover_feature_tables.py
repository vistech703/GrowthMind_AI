from pathlib import Path
import pandas as pd

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")

FOLDERS = ["cleaned_data", "feature_data", "models"]
KEYWORDS = ["customer_360", "purchase", "feature", "train", "propensity"]

print("=" * 68)
print("GROWTHMIND AI - EXISTING FEATURE TABLE DISCOVERY")
print("=" * 68)

for folder_name in FOLDERS:
    folder = ROOT / folder_name
    print(f"\nFOLDER: {folder}")

    if not folder.exists():
        print("Not found")
        continue

    files = sorted(folder.glob("*.csv"))
    matches = [
        f for f in files
        if any(word in f.name.lower() for word in KEYWORDS)
    ]

    if not matches:
        print("No matching CSV files found.")
        continue

    for file in matches:
        try:
            df = pd.read_csv(file, nrows=5)
            print(f"\nFile: {file.name}")
            print(f"Columns in sample: {len(df.columns)}")
            print("Shape of 5-row sample:", df.shape)
            print("First 50 columns:", list(df.columns[:50]))
        except Exception as exc:
            print(f"Could not inspect {file.name}: {exc}")

print("\nDISCOVERY COMPLETE - files were only read, not modified.")
