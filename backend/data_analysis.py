import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

df = pd.read_json(DATA_DIR / "raw" / "plaques.json")

# Dataset dimensions
print("\n--- DATASET OVERVIEW ---")
print("Records:", df.shape[0])
print("Columns:", df.shape[1])

# Missing values
print("\n--- MISSING VALUES ---")
print(df.isna().sum())

# Duplicate identifiers
print("\n--- DUPLICATES ---")
print(df["index_plaque"].duplicated().sum())

# Historical categories
print("\n--- HISTORICAL CATEGORIES ---")
print(df["objet_1"].value_counts())

# Historical periods
print("\n--- HISTORICAL PERIODS ---")
print(df["periode_1"].value_counts())

# Missing value percentages
report = pd.DataFrame({
    "missing_count": df.isna().sum(),
    "missing_percentage": df.isna().mean() * 100
})

report.to_csv(DATA_DIR / "processed" / "quality_report.csv")

print("\nQuality report exported successfully.")