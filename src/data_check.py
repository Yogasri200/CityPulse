import pandas as pd
import os

DATA_DIR = "data/raw"

files = [
    "locations.csv",
    "time.csv",
    "dates.csv",
    "weather.csv",
    "traffic_flow.csv",
    "emergency_trips.csv"
]

print("🔍 CITYPULSE DATA QUALITY CHECK")
print("=" * 40)

for file in files:

    path = os.path.join(DATA_DIR, file)

    df = pd.read_csv(path, keep_default_na=False)

    print(f"\n📄 {file}")
    print(f"Rows    : {len(df)}")
    print(f"Columns : {len(df.columns)}")

    missing = df.isnull().sum().sum()

    print(f"Missing : {missing}")

print("\n" + "=" * 40)
print("✅ Data quality check completed!")