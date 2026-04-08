import pandas as pd
from datetime import datetime
import os

def transform():
    print("Loading combined data...")
    df = pd.read_parquet('data/processed/contracts_combined.parquet')

    # --- Rename to clean readable names ---
    df = df.rename(columns={
        'contract_award_unique_key':             'Contract ID',
        'recipient_name':                        'Contractor',
        'awarding_agency_name':                  'Agency',
        'awarding_sub_agency_name':              'Sub Agency',
        'federal_action_obligation':             'Obligated Amount',
        'base_and_all_options_value':            'Total Contract Value',
        'period_of_performance_start_date':      'Start Date',
        'period_of_performance_current_end_date':'End Date',
        'transaction_description':               'Description',
        'recipient_city_name':                   'Contractor City',
        'recipient_state_code':                  'Contractor State',
        'naics_description':                     'Industry',
        'type_of_contract_pricing':              'Pricing Type',
        'award_type':                            'Award Type',
        'extent_competed':                       'Competition Type',
        'primary_place_of_performance_state_code':'Performance State',
        'primary_place_of_performance_city_name': 'Performance City'
    })

    # --- Clean dollar amounts ---
    df['Obligated Amount'] = pd.to_numeric(
        df['Obligated Amount'], errors='coerce'
    )
    df['Total Contract Value'] = pd.to_numeric(
        df['Total Contract Value'], errors='coerce'
    )
    df = df[df['Obligated Amount'] > 0].dropna(subset=['Obligated Amount'])

    # --- Parse dates ---
    df['Start Date'] = pd.to_datetime(df['Start Date'], errors='coerce')
    df['End Date'] = pd.to_datetime(df['End Date'], errors='coerce')
    df = df.dropna(subset=['Start Date', 'End Date'])

    # --- Remove duplicates ---
    df = df.drop_duplicates(subset=['Contract ID'])

    # --- Derived columns ---
    today = datetime.now()
    df['Days Remaining'] = (df['End Date'] - today).dt.days

    df['Risk Flag'] = df['Days Remaining'].apply(
        lambda x: 'EXPIRED'  if x < 0
        else ('HIGH'   if x < 30
        else ('MEDIUM' if x < 90
        else  'LOW'))
    )

    df['Contract Size'] = df['Obligated Amount'].apply(
        lambda x: 'Large ($1M+)'      if x >= 1_000_000
        else ('Mid ($100K-$1M)'       if x >= 100_000
        else  'Small (Under $100K)')
    )

    # --- Clean text ---
    df['Contractor'] = df['Contractor'].str.strip().str.title()
    df['Agency'] = df['Agency'].str.strip()
    df['Contractor State'] = df['Contractor State'].str.upper().str.strip()
    df['Performance State'] = df['Performance State'].str.upper().str.strip()

    print(f"\nClean dataset: {len(df):,} rows")
    print(f"\nRisk breakdown:\n{df['Risk Flag'].value_counts()}")
    print(f"\nContract size breakdown:\n{df['Contract Size'].value_counts()}")

    os.makedirs('data/processed', exist_ok=True)
    df.to_parquet('data/processed/contracts_clean.parquet', index=False)
    print("\nSaved to data/processed/contracts_clean.parquet")
    return df

if __name__ == '__main__':
    transform()