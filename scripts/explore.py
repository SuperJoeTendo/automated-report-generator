# scripts/explore.py
import pandas as pd

# Read just the first 5 rows to see column names without loading everything
df_sample = pd.read_csv(
    'data/raw/FY2026_All_Contracts_Full_20260307_1.csv',
    nrows=5,
    low_memory=False
)

print("COLUMNS:")
for col in df_sample.columns:
    print(f"  {col}")

print(f"\nTotal columns: {len(df_sample.columns)}")