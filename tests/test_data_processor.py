import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
import pytest

from src.data_processor import (
    replace_missing_values,
    remove_duplicates,
    parse_dates,
    handle_missing_values,
    missing_value_report,
)


def make_df():
    return pd.DataFrame({
        "YEAR": [2020, 2020, 2021],
        "DOY":  [1, 2, 3],
        "T2M":  [25.0, -999, 27.0],
        "T2M_MAX": [30.0, 32.0, -999],
        "T2M_MIN": [20.0, 21.0, 22.0],
        "T2M_RANGE": [10.0, 11.0, 12.0],
        "PRECTOTCORR": [0.0, 5.0, 2.0],
        "RH2M": [60.0, 65.0, 70.0],
        "WS2M": [3.0, 4.0, 5.0],
        "WS2M_MAX": [6.0, 7.0, 8.0],
        "PS": [95.0, 95.1, 95.2],
        "QV2M": [10.0, 11.0, 12.0],
    })


def test_replace_missing_values_removes_sentinel():
    df = make_df()
    result = replace_missing_values(df)
    assert (result == -999).sum().sum() == 0
    assert result["T2M"].isna().sum() == 1
    assert result["T2M_MAX"].isna().sum() == 1


def test_replace_missing_values_does_not_modify_original():
    df = make_df()
    replace_missing_values(df)
    assert (df == -999).sum().sum() > 0  # original unchanged


def test_remove_duplicates():
    df = make_df()
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    result = remove_duplicates(df)
    assert result.duplicated().sum() == 0
    assert len(result) == 3


def test_parse_dates_creates_date_column():
    df = make_df()
    result = parse_dates(df)
    assert "Date" in result.columns
    assert pd.api.types.is_datetime64_any_dtype(result["Date"])


def test_parse_dates_extracts_month():
    df = make_df()
    result = parse_dates(df)
    assert "Month" in result.columns
    assert result["Month"].iloc[0] == result["Date"].iloc[0].month


def test_handle_missing_values_drops_mostly_empty_rows():
    df = make_df()
    df = replace_missing_values(df)
    # Make one row mostly NaN
    df.iloc[1, 2:] = np.nan
    result = handle_missing_values(df)
    assert len(result) < len(df)


def test_handle_missing_values_no_nan_after_fill():
    df = make_df()
    df = replace_missing_values(df)
    df = parse_dates(df)
    result = handle_missing_values(df)
    assert result.isnull().sum().sum() == 0


def test_missing_value_report_rows_removed():
    df_before = make_df()
    df_after = df_before.iloc[:2].copy()
    report = missing_value_report(df_before, df_after)
    assert report["rows_removed"] == 1
