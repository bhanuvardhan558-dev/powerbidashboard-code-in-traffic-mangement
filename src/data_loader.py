"""
data_loader.py
--------------
Loads and transforms the Smart Traffic Management Excel dataset.
Preserves the original file — all work is done on a copy.
"""

import pandas as pd


EXCEL_PATH = "data/traffic_management_dashboard_ready_100_records_one_datetime.xlsx"
SHEET_NAME = "Traffic Data"


def load_dataset(path: str = EXCEL_PATH) -> pd.DataFrame:
    """
    Load the raw Excel dataset and return a clean, transformed DataFrame.

    Parameters
    ----------
    path : str
        Path to the Excel file (relative or absolute).

    Returns
    -------
    pd.DataFrame
        Transformed DataFrame ready for analysis.
    """
    # Load original — never modify df_raw
    df_raw = pd.read_excel(path, sheet_name=SHEET_NAME)
    df = df_raw.copy()

    # -----------------------------------------------------------------
    # Convert Excel serial date numbers to Python datetime
    # Excel stores dates as days since 1899-12-30
    # -----------------------------------------------------------------
    df["Date"] = pd.to_datetime(df["Date"], unit="D", origin="1899-12-30")
    df["DateTime"] = pd.to_datetime(df["DateTime"], unit="D", origin="1899-12-30")

    # -----------------------------------------------------------------
    # Derive time features from DateTime
    # -----------------------------------------------------------------
    df["Year"] = df["DateTime"].dt.year
    df["Month"] = df["DateTime"].dt.month
    df["MonthName"] = df["DateTime"].dt.strftime("%b")
    df["Day"] = df["DateTime"].dt.day
    df["Hour"] = df["DateTime"].dt.hour

    return df


def dataset_summary(df: pd.DataFrame) -> None:
    """Print a quick summary of the loaded dataset."""
    print("=" * 60)
    print("DATASET SUMMARY")
    print("=" * 60)
    print(f"Shape            : {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"Date range       : {df['DateTime'].min().date()} → {df['DateTime'].max().date()}")
    print(f"Unique locations : {df['Location'].nunique()}")
    print(f"Unique sensors   : {df['SensorID'].nunique()}")
    print(f"\nMissing values:")
    print(df.isnull().sum().to_string())
    print(f"\nDuplicate rows   : {df.duplicated().sum()}")
    print(f"\nColumn dtypes:")
    print(df.dtypes.to_string())
    print("=" * 60)
