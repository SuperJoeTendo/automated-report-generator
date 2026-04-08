# scripts/main.py
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from extract import extract
from transform import transform
from report import generate_report
from email_report import send_report
from datetime import datetime

if __name__ == '__main__':
    print("=" * 55)
    print("  BENSON ANALYTICS — CONTRACT REPORT PIPELINE")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    print("\n[1/3] Extracting and merging raw CSV files...")
    extract()

    print("\n[2/3] Cleaning and transforming data...")
    transform()

    print("\n[3/3] Generating Excel report...")
    output_file = generate_report()

    print("\n[4/4] Emailing report...")
    send_report(output_file, "jbenso11@yahoo.com")

    print("\n" + "=" * 55)
    print(f"  COMPLETE. Report: {output_file}")
    print("=" * 55)