import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import pytest

from app.utils import filter_by_year, calc_monthly_aggregates, get_country_colors, COUNTRIES


def make_df():
    return pd.DataFrame({
        "Country": ["Ethiopia"] * 6,
        "YEAR":  [2018, 2019, 2020, 2021, 2022, 2023],
        "Month": [1, 1, 1, 1, 1, 1],
        "T2M":   [25.0, 26.0, 27.0, 28.0, 29.0, 30.0],
        "PRECTOTCORR": [5.0, 3.0, 0.0, 8.0, 2.0, 4.0],
    })


def test_filter_by_year_keeps_correct_rows():
    df = make_df()
    result = filter_by_year(df, 2019, 2021)
    assert result["YEAR"].min() >= 2019
    assert result["YEAR"].max() <= 2021
    assert len(result) == 3


def test_filter_by_year_empty_when_no_match():
    df = make_df()
    result = filter_by_year(df, 2030, 2035)
    assert len(result) == 0


def test_calc_monthly_aggregates_columns():
    df = make_df()
    result = calc_monthly_aggregates(df)
    assert "T2M_mean" in result.columns
    assert "PRECTOTCORR_sum" in result.columns


def test_get_country_colors_returns_correct_keys():
    subset = ["Ethiopia", "Kenya"]
    colors = get_country_colors(subset)
    assert set(colors.keys()) == set(subset)
    assert all(isinstance(v, str) and v.startswith("#") for v in colors.values())


def test_get_country_colors_all_countries():
    colors = get_country_colors(COUNTRIES)
    assert len(colors) == 5


def test_load_clean_data_raises_when_missing():
    from app.utils import load_clean_data
    with pytest.raises(FileNotFoundError):
        load_clean_data("NonExistentCountry")
