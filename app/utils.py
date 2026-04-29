import os
import pandas as pd

COUNTRIES = ["Ethiopia", "Kenya", "Sudan", "Tanzania", "Nigeria"]

COUNTRY_COLORS = {
    "Ethiopia": "#E63946",
    "Kenya":    "#2A9D8F",
    "Sudan":    "#E9C46A",
    "Tanzania": "#264653",
    "Nigeria":  "#F4A261",
}


def load_clean_data(country):
    path = f"data/{country.lower()}_clean.csv"
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"{path} not found. Run the {country} EDA notebook first."
        )
    return pd.read_csv(path, parse_dates=["Date"])


def filter_by_year(df, min_year, max_year):
    return df[(df["YEAR"] >= min_year) & (df["YEAR"] <= max_year)].copy()


def calc_monthly_aggregates(df):
    return (
        df.groupby(["Country", "YEAR", "Month"])
        .agg(T2M_mean=("T2M", "mean"), PRECTOTCORR_sum=("PRECTOTCORR", "sum"))
        .reset_index()
    )


def get_country_colors(countries):
    return {c: COUNTRY_COLORS[c] for c in countries if c in COUNTRY_COLORS}
