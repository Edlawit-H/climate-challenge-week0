import os
import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "YEAR", "DOY", "T2M", "T2M_MAX", "T2M_MIN",
    "T2M_RANGE", "PRECTOTCORR", "RH2M", "WS2M",
    "WS2M_MAX", "PS", "QV2M"
]


def load_country_data(filepath, country_name):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    df = pd.read_csv(filepath, comment="-", on_bad_lines="skip")

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df["Country"] = country_name
    return df


def replace_missing_values(df):
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = df[numeric_cols].replace(-999, np.nan)
    return df


def remove_duplicates(df):
    before = len(df)
    df = df.drop_duplicates()
    print(f"Removed {before - len(df)} duplicate rows")
    return df


def parse_dates(df):
    df = df.copy()
    df["Date"] = pd.to_datetime(df["YEAR"] * 1000 + df["DOY"], format="%Y%j")
    df["Month"] = df["Date"].dt.month
    return df


def handle_missing_values(df):
    df = df.copy()
    missing_frac = df.isnull().mean(axis=1)
    df = df[missing_frac <= 0.30]
    df = df.ffill()
    return df


def export_clean_data(df, country):
    os.makedirs("data", exist_ok=True)
    path = f"data/{country.lower()}_clean.csv"
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")
    return path


def missing_value_report(df_before, df_after):
    return {
        "before": df_before.isnull().sum().to_dict(),
        "after": df_after.isnull().sum().to_dict(),
        "rows_removed": len(df_before) - len(df_after),
    }
