"""
main.py
-------
Entry point — runs the full Smart Traffic Management analysis pipeline:

    1. Load & transform dataset
    2. Data quality assessment
    3. EDA & statistical analysis
    4. All 24 SQL queries
    5. All 10 visualizations

Usage
-----
    python main.py
    python main.py --data path/to/your_file.xlsx
    python main.py --no-charts
"""

import argparse
import os

from src.data_loader import load_dataset, dataset_summary
from src.eda import run_full_eda
from src.sql_analysis import run_all_queries
from src.visualizations import run_all_charts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Smart Traffic Management System — Full Data Analysis"
    )
    parser.add_argument(
        "--data",
        default="data/traffic_management_dashboard_ready_100_records_one_datetime.xlsx",
        help="Path to the Excel dataset (default: data/ folder)",
    )
    parser.add_argument(
        "--no-charts",
        action="store_true",
        help="Skip chart generation (useful for headless environments)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    print("=" * 60)
    print("  SMART TRAFFIC MANAGEMENT SYSTEM — DATA ANALYSIS")
    print("=" * 60)

    # ── Step 1: Load & Transform ─────────────────────────────────────
    print("\n[1/4] Loading dataset...")
    df = load_dataset(args.data)
    dataset_summary(df)

    # ── Step 2: EDA & Statistical Analysis ───────────────────────────
    print("\n[2/4] Running EDA & statistical analysis...")
    eda_results = run_full_eda(df)

    # ── Step 3: SQL Analysis ─────────────────────────────────────────
    print("\n[3/4] Running SQL queries...")
    sql_results = run_all_queries(df)

    # ── Step 4: Visualizations ───────────────────────────────────────
    if not args.no_charts:
        print("\n[4/4] Generating visualizations...")
        os.makedirs("outputs", exist_ok=True)
        run_all_charts(df)
    else:
        print("\n[4/4] Chart generation skipped (--no-charts flag).")

    print("\n" + "=" * 60)
    print("  ANALYSIS COMPLETE")
    print("  Charts saved to:   ./outputs/")
    print("=" * 60)


if __name__ == "__main__":
    main()
