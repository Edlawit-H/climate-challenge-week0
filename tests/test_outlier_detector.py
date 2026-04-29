import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
import pytest

from src.outlier_detector import compute_zscores, flag_outliers, outlier_report, OUTLIER_COLUMNS


def make_df():
    np.random.seed(42)
    n = 100
    data = {col: np.random.normal(25, 3, n) for col in OUTLIER_COLUMNS}
    # Add one obvious outlier
    data["T2M"][0] = 999.0
    return pd.DataFrame(data)


def test_compute_zscores_adds_columns():
    df = make_df()
    result = compute_zscores(df, OUTLIER_COLUMNS)
    for col in OUTLIER_COLUMNS:
        assert f"{col}_zscore" in result.columns


def test_compute_zscores_preserves_row_count():
    df = make_df()
    result = compute_zscores(df, OUTLIER_COLUMNS)
    assert len(result) == len(df)


def test_flag_outliers_detects_extreme_value():
    df = make_df()
    df = compute_zscores(df, OUTLIER_COLUMNS)
    df = flag_outliers(df)
    # Row 0 has T2M=999 which should be flagged
    assert df["T2M_outlier"].iloc[0] == True


def test_flag_outliers_preserves_row_count():
    df = make_df()
    df = compute_zscores(df, OUTLIER_COLUMNS)
    result = flag_outliers(df)
    assert len(result) == len(df)


def test_flag_outliers_raises_without_zscores():
    df = make_df()
    with pytest.raises(KeyError):
        flag_outliers(df)


def test_outlier_report_structure():
    df = make_df()
    df = compute_zscores(df, OUTLIER_COLUMNS)
    df = flag_outliers(df)
    report = outlier_report(df)
    for col in OUTLIER_COLUMNS:
        assert col in report
        assert "count" in report[col]
        assert "percentage" in report[col]
        assert "total" in report[col]


def test_outlier_report_percentage_correct():
    df = make_df()
    df = compute_zscores(df, OUTLIER_COLUMNS)
    df = flag_outliers(df)
    report = outlier_report(df)
    for col, stats in report.items():
        expected = round(stats["count"] / stats["total"] * 100, 2)
        assert abs(stats["percentage"] - expected) < 0.01
