import pandas as pd
import os

COLUMNS_TO_KEEP = [
    'contract_award_unique_key',
    'recipient_name',
    'awarding_agency_name',
    'awarding_sub_agency_name',
    'federal_action_obligation',
    'base_and_all_options_value',
    'period_of_performance_start_date',
    'period_of_performance_current_end_date',
    'transaction_description',
    'recipient_city_name',
    'recipient_state_code',
    'naics_description',
    'type_of_contract_pricing',
    'award_type',
    'extent_competed',
    'primary_place_of_performance_state_code',
    'primary_place_of_performance_city_name'
]

def load_large_csv(filepath, cols):
    print(f"Loading {os.path.basename(filepath)}...")
    chunks = []
    for chunk in pd.read_csv(
        filepath,
        usecols=lambda c: c in cols,
        chunksize=50_000,
        low_memory=False
    ):
        chunks.append(chunk)
    df = pd.concat(chunks, ignore_index=True)
    print(f"  Loaded {len(df):,} rows")
    return df

def extract():
    file1 = 'data/raw/FY2026_All_Contracts_Full_20260307_1.csv'
    file2 = 'data/raw/FY2026_All_Contracts_Full_20260307_2.csv'

    df1 = load_large_csv(file1, COLUMNS_TO_KEEP)
    df2 = load_large_csv(file2, COLUMNS_TO_KEEP)

    df = pd.concat([df1, df2], ignore_index=True)
    print(f"\nCombined total: {len(df):,} rows")

    os.makedirs('data/processed', exist_ok=True)
    df.to_parquet('data/processed/contracts_combined.parquet', index=False)
    print("Saved to data/processed/contracts_combined.parquet")
    return df

if __name__ == '__main__':
    extract()