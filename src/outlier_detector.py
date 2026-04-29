import pandas as pd
from scipy import stats

OUTLIER_COLUMNS = [
    "T2M", "T2M_MAX", "T2M_MIN",
    "PRECTOTCORR", "RH2M", "WS2M", "WS2M_MAX"
]


def compute_zscores(df, columns):
    df = df.copy()
    for col in columns:
        if col in df.columns:
            df[f"{col}_zscore"] = stats.zscore(df[col], nan_policy="omit")
    return df


def flag_outliers(df, threshold=3.0):
    df = df.copy()
    for col in OUTLIER_COLUMNS:
        z_col = f"{col}_zscore"
        if z_col not in df.columns:
            raise KeyError(f"{z_col} not found — run compute_zscores first")
        df[f"{col}_outlier"] = df[z_col].abs() > threshold
    return df


def outlier_report(df):
    report = {}
    for col in OUTLIER_COLUMNS:
        flag_col = f"{col}_outlier"
        if flag_col in df.columns:
            total = len(df)
            count = int(df[flag_col].sum())
            report[col] = {
                "count": count,
                "percentage": round(count / total * 100, 2) if total > 0 else 0,
                "total": total,
            }
    return report
