import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from datetime import datetime
import os

DARK_BLUE  = '1F3864'
LIGHT_BLUE = 'D6E4F0'
RED        = 'C00000'
ORANGE     = 'E26B0A'
WHITE      = 'FFFFFF'

def style_header(ws, row, num_cols):
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = PatternFill(start_color=DARK_BLUE, fill_type='solid')
        cell.font = Font(color=WHITE, bold=True, size=11)
        cell.alignment = Alignment(horizontal='center', vertical='center')

def auto_size(ws):
    for col in ws.columns:
        max_len = max(
            (len(str(cell.value)) for cell in col if cell.value), default=10
        )
        ws.column_dimensions[
            get_column_letter(col[0].column)
        ].width = min(max_len + 4, 55)

def generate_report():
    print("Loading clean data...")
    df = pd.read_parquet('data/processed/contracts_clean.parquet')
    today = datetime.now()
    wb = Workbook()

    # ==================================
    # SHEET 1: EXECUTIVE SUMMARY
    # ==================================
    ws1 = wb.active
    ws1.title = 'Executive Summary'

    ws1['A1'] = 'FY2026 FEDERAL CONTRACT PORTFOLIO REPORT'
    ws1['A1'].font = Font(bold=True, size=18, color=DARK_BLUE)
    ws1['A2'] = f'Generated: {today.strftime("%B %d, %Y at %I:%M %p")}'
    ws1['A2'].font = Font(size=11, italic=True)
    ws1['A3'] = 'Source: USASpending.gov — FY2026 All Contracts Full Dataset'
    ws1['A3'].font = Font(size=10, color='808080')

    ws1['A5'] = 'KEY METRICS'
    ws1['A5'].font = Font(bold=True, size=13, color=DARK_BLUE)

    metrics = [
        ('Total Contract Records',        f"{len(df):,}"),
        ('Total Obligated Value',          f"${df['Obligated Amount'].sum():,.0f}"),
        ('Average Contract Value',         f"${df['Obligated Amount'].mean():,.0f}"),
        ('Largest Single Contract',        f"${df['Obligated Amount'].max():,.0f}"),
        ('HIGH Risk (Expiring < 30 days)', f"{len(df[df['Risk Flag'] == 'HIGH']):,}"),
        ('MEDIUM Risk (Expiring < 90 days)',f"{len(df[df['Risk Flag'] == 'MEDIUM']):,}"),
        ('Expired Contracts',              f"{len(df[df['Risk Flag'] == 'EXPIRED']):,}"),
        ('Unique Agencies',                f"{df['Agency'].nunique():,}"),
        ('Unique Contractors',             f"{df['Contractor'].nunique():,}"),
        ('States with Active Contracts',   f"{df['Performance State'].nunique():,}"),
        ('Industries Covered (NAICS)',     f"{df['Industry'].nunique():,}"),
    ]

    for i, (label, value) in enumerate(metrics, start=6):
        ws1[f'A{i}'] = label
        ws1[f'B{i}'] = value
        ws1[f'A{i}'].font = Font(bold=True)
        if i % 2 == 0:
            for col in ['A', 'B']:
                ws1[f'{col}{i}'].fill = PatternFill(
                    start_color=LIGHT_BLUE, fill_type='solid'
                )

    ws1.column_dimensions['A'].width = 42
    ws1.column_dimensions['B'].width = 28

    # ==================================
    # SHEET 2: RISK DASHBOARD
    # ==================================
    ws2 = wb.create_sheet('Risk Dashboard')

    risk_df = df[df['Risk Flag'].isin(['HIGH', 'MEDIUM'])].sort_values('Days Remaining')
    display_cols = [
        'Contract ID', 'Contractor', 'Agency',
        'Obligated Amount', 'End Date', 'Days Remaining', 'Risk Flag'
    ]
    risk_display = risk_df[display_cols].head(500)

    ws2['A1'] = 'AT-RISK CONTRACTS'
    ws2['A1'].font = Font(bold=True, size=16, color=RED)
    ws2['A2'] = f'Contracts expiring within 90 days — {len(risk_df):,} total'
    ws2['A2'].font = Font(italic=True)

    style_header(ws2, 4, len(display_cols))
    for col_num, col_name in enumerate(display_cols, 1):
        ws2.cell(row=4, column=col_num).value = col_name

    risk_colors = {'HIGH': RED, 'MEDIUM': ORANGE}
    for row_num, row_data in enumerate(
        dataframe_to_rows(risk_display, index=False, header=False), 5
    ):
        for col_num, value in enumerate(row_data, 1):
            ws2.cell(row=row_num, column=col_num, value=value)
        risk_val = ws2.cell(row=row_num, column=7).value
        if risk_val in risk_colors:
            for c in range(1, 8):
                ws2.cell(row=row_num, column=c).fill = PatternFill(
                    start_color=risk_colors[risk_val], fill_type='solid'
                )
                ws2.cell(row=row_num, column=c).font = Font(color=WHITE)

    auto_size(ws2)

    # ==================================
    # SHEET 3: TOP AGENCIES
    # ==================================
    ws3 = wb.create_sheet('Top Agencies')

    agency_df = df.groupby('Agency').agg(
        Contracts        = ('Contract ID',       'count'),
        Total_Value      = ('Obligated Amount',  'sum'),
        Avg_Value        = ('Obligated Amount',  'mean'),
        High_Risk_Count  = ('Risk Flag', lambda x: (x == 'HIGH').sum())
    ).reset_index().sort_values('Total_Value', ascending=False).head(25)

    ws3['A1'] = 'TOP 25 AGENCIES BY OBLIGATED VALUE'
    ws3['A1'].font = Font(bold=True, size=16, color=DARK_BLUE)

    style_header(ws3, 3, len(agency_df.columns))
    for col_num, col_name in enumerate(agency_df.columns, 1):
        ws3.cell(row=3, column=col_num).value = col_name

    for row_num, row_data in enumerate(
        dataframe_to_rows(agency_df, index=False, header=False), 4
    ):
        for col_num, value in enumerate(row_data, 1):
            ws3.cell(row=row_num, column=col_num, value=value)

    chart = BarChart()
    chart.title = 'Top 25 Agencies — Total Obligated Value'
    chart.y_axis.title = 'Total Value ($)'
    chart.width = 30
    chart.height = 18
    data_ref = Reference(ws3, min_col=3, min_row=3, max_row=len(agency_df) + 3)
    cats    = Reference(ws3, min_col=1, min_row=4, max_row=len(agency_df) + 3)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats)
    ws3.add_chart(chart, 'G3')
    auto_size(ws3)

    # ==================================
    # SHEET 4: TOP CONTRACTORS
    # ==================================
    ws4 = wb.create_sheet('Top Contractors')

    contractor_df = df.groupby('Contractor').agg(
        Contracts        = ('Contract ID',      'count'),
        Total_Value      = ('Obligated Amount', 'sum'),
        Agencies_Served  = ('Agency',           'nunique'),
        States_Active    = ('Performance State','nunique')
    ).reset_index().sort_values('Total_Value', ascending=False).head(50)

    ws4['A1'] = 'TOP 50 CONTRACTORS BY TOTAL AWARD VALUE'
    ws4['A1'].font = Font(bold=True, size=16, color=DARK_BLUE)

    style_header(ws4, 3, len(contractor_df.columns))
    for col_num, col_name in enumerate(contractor_df.columns, 1):
        ws4.cell(row=3, column=col_num).value = col_name

    for row_num, row_data in enumerate(
        dataframe_to_rows(contractor_df, index=False, header=False), 4
    ):
        for col_num, value in enumerate(row_data, 1):
            ws4.cell(row=row_num, column=col_num, value=value)

    auto_size(ws4)

    # ==================================
    # SHEET 5: BY STATE
    # ==================================
    ws5 = wb.create_sheet('By State')

    state_df = df.groupby('Performance State').agg(
        Contracts           = ('Contract ID',      'count'),
        Total_Value         = ('Obligated Amount', 'sum'),
        Unique_Contractors  = ('Contractor',       'nunique'),
        Unique_Agencies     = ('Agency',           'nunique')
    ).reset_index().sort_values('Total_Value', ascending=False)

    ws5['A1'] = 'CONTRACT DISTRIBUTION BY PERFORMANCE STATE'
    ws5['A1'].font = Font(bold=True, size=16, color=DARK_BLUE)

    style_header(ws5, 3, len(state_df.columns))
    for col_num, col_name in enumerate(state_df.columns, 1):
        ws5.cell(row=3, column=col_num).value = col_name

    for row_num, row_data in enumerate(
        dataframe_to_rows(state_df, index=False, header=False), 4
    ):
        for col_num, value in enumerate(row_data, 1):
            ws5.cell(row=row_num, column=col_num, value=value)

    auto_size(ws5)

    # ==================================
    # SHEET 6: INDUSTRY BREAKDOWN
    # ==================================
    ws6 = wb.create_sheet('By Industry')

    industry_df = df.groupby('Industry').agg(
        Contracts   = ('Contract ID',      'count'),
        Total_Value = ('Obligated Amount', 'sum'),
        Avg_Value   = ('Obligated Amount', 'mean')
    ).reset_index().sort_values('Total_Value', ascending=False).head(30)

    ws6['A1'] = 'TOP 30 INDUSTRIES BY OBLIGATED VALUE (NAICS)'
    ws6['A1'].font = Font(bold=True, size=16, color=DARK_BLUE)

    style_header(ws6, 3, len(industry_df.columns))
    for col_num, col_name in enumerate(industry_df.columns, 1):
        ws6.cell(row=3, column=col_num).value = col_name

    for row_num, row_data in enumerate(
        dataframe_to_rows(industry_df, index=False, header=False), 4
    ):
        for col_num, value in enumerate(row_data, 1):
            ws6.cell(row=row_num, column=col_num, value=value)

    auto_size(ws6)

    # --- Save ---
    os.makedirs('output', exist_ok=True)
    filename = f'output/FY2026_Contract_Report_{today.strftime("%Y%m%d_%H%M")}.xlsx'
    wb.save(filename)
    print(f"\nReport saved: {filename}")
    return filename

if __name__ == '__main__':
    generate_report()