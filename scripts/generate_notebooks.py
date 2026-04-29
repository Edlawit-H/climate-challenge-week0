"""
Run this to regenerate all notebooks:
    python scripts/generate_notebooks.py
"""

import json, os

COUNTRIES = ["Ethiopia", "Kenya", "Sudan", "Tanzania", "Nigeria"]


def md(source):
    return {"cell_type": "markdown", "metadata": {}, "source": source}


def code(source):
    return {"cell_type": "code", "execution_count": None,
            "metadata": {}, "outputs": [], "source": source}


def eda_notebook(country):
    c = country.lower()
    cells = [
        md(f"# {country} Climate EDA\nNASA POWER data — 2015 to 2026"),

        md("## 1. Imports"),
        code(
            "import sys\n"
            "sys.path.insert(0, '..')\n\n"
            "import numpy as np\n"
            "import pandas as pd\n"
            "import matplotlib.pyplot as plt\n"
            "import seaborn as sns\n"
            "from scipy import stats\n\n"
            "plt.style.use('seaborn-v0_8-whitegrid')\n"
            f"COUNTRY = '{country}'"
        ),

        md("## 2. Load Data"),
        code(
            f"df = pd.read_csv('../data/{c}.csv', comment='-', on_bad_lines='skip')\n"
            f"df['Country'] = '{country}'\n"
            "print(df.shape)\n"
            "df.head()"
        ),

        md("## 3. Replace -999 with NaN\n-999 is NASA's code for missing data."),
        code(
            "df = df.replace(-999, np.nan)\n"
            "print('Missing values per column:')\n"
            "print(df.isnull().sum())"
        ),

        md("## 4. Remove Duplicates"),
        code(
            "print('Duplicate rows:', df.duplicated().sum())\n"
            "df = df.drop_duplicates()\n"
            "print('Shape after removing duplicates:', df.shape)"
        ),

        md("## 5. Parse Dates\nCombine YEAR and DOY into a proper date column."),
        code(
            "df['Date'] = pd.to_datetime(df['YEAR'] * 1000 + df['DOY'], format='%Y%j')\n"
            "df['Month'] = df['Date'].dt.month\n"
            "df[['YEAR', 'DOY', 'Date', 'Month']].head()"
        ),

        md("## 6. Summary Statistics"),
        code("df.describe().round(2)"),
        md("Write your interpretation here after running the cell."),

        md("## 7. Missing Value Report"),
        code(
            "missing = df.isnull().sum()\n"
            "pct = (missing / len(df) * 100).round(2)\n"
            "pd.DataFrame({'Count': missing, 'Percent': pct}).sort_values('Percent', ascending=False)"
        ),

        md("## 8. Handle Missing Values\nDrop rows with >30% missing, then forward-fill the rest."),
        code(
            "before = len(df)\n"
            "df = df[df.isnull().mean(axis=1) <= 0.30]\n"
            "df = df.ffill()\n"
            "print(f'Rows removed: {before - len(df)}')\n"
            "print(f'Missing after fill: {df.isnull().sum().sum()}')"
        ),

        md("## 9. Outlier Detection (Z-Score)\nFlag values more than 3 std deviations from the mean."),
        code(
            "outlier_cols = ['T2M', 'T2M_MAX', 'T2M_MIN', 'PRECTOTCORR', 'RH2M', 'WS2M', 'WS2M_MAX']\n\n"
            "for col in outlier_cols:\n"
            "    df[f'{col}_z'] = stats.zscore(df[col], nan_policy='omit')\n\n"
            "print('Outlier counts (|Z| > 3):')\n"
            "for col in outlier_cols:\n"
            "    n = (df[f'{col}_z'].abs() > 3).sum()\n"
            "    print(f'  {col}: {n}')"
        ),
        md("We keep outliers — they may represent real extreme weather events."),

        md("## 10. Export Clean Data"),
        code(
            "import os\n"
            "os.makedirs('../data', exist_ok=True)\n"
            "drop_cols = [c for c in df.columns if c.endswith('_z')]\n"
            "df.drop(columns=drop_cols).to_csv(f'../data/{c}_clean.csv', index=False)\n"
            f"print('Saved to data/{c}_clean.csv')"
        ),

        md("## 11. Monthly Average Temperature"),
        code(
            "monthly_temp = df.set_index('Date')['T2M'].resample('ME').mean().reset_index()\n\n"
            "fig, ax = plt.subplots(figsize=(12, 4))\n"
            "ax.plot(monthly_temp['Date'], monthly_temp['T2M'], color='tomato')\n"
            "warmest = monthly_temp.loc[monthly_temp['T2M'].idxmax()]\n"
            "coolest = monthly_temp.loc[monthly_temp['T2M'].idxmin()]\n"
            "ax.annotate(f\"Warmest {warmest['T2M']:.1f}°C\", xy=(warmest['Date'], warmest['T2M']),\n"
            "            xytext=(10, 5), textcoords='offset points', color='red', fontsize=8,\n"
            "            arrowprops=dict(arrowstyle='->', color='red'))\n"
            "ax.annotate(f\"Coolest {coolest['T2M']:.1f}°C\", xy=(coolest['Date'], coolest['T2M']),\n"
            "            xytext=(10, -15), textcoords='offset points', color='blue', fontsize=8,\n"
            "            arrowprops=dict(arrowstyle='->', color='blue'))\n"
            f"ax.set_title('{country} — Monthly Average Temperature')\n"
            "ax.set_xlabel('Date'); ax.set_ylabel('T2M (°C)')\n"
            "plt.tight_layout(); plt.show()"
        ),

        md("## 12. Monthly Total Precipitation"),
        code(
            "monthly_rain = df.set_index('Date')['PRECTOTCORR'].resample('ME').sum().reset_index()\n\n"
            "fig, ax = plt.subplots(figsize=(12, 4))\n"
            "ax.bar(monthly_rain['Date'], monthly_rain['PRECTOTCORR'], color='steelblue', width=20)\n"
            f"ax.set_title('{country} — Monthly Total Precipitation')\n"
            "ax.set_xlabel('Date'); ax.set_ylabel('PRECTOTCORR (mm)')\n"
            "plt.tight_layout(); plt.show()"
        ),

        md("## 13. Correlation Heatmap"),
        code(
            "num_cols = ['T2M', 'T2M_MAX', 'T2M_MIN', 'T2M_RANGE',\n"
            "            'PRECTOTCORR', 'RH2M', 'WS2M', 'WS2M_MAX', 'PS', 'QV2M']\n"
            "corr = df[num_cols].corr()\n\n"
            "fig, ax = plt.subplots(figsize=(10, 8))\n"
            "sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdBu_r',\n"
            "            vmin=-1, vmax=1, center=0, ax=ax)\n"
            f"ax.set_title('{country} — Correlation Heatmap')\n"
            "plt.tight_layout(); plt.show()"
        ),
        md("**Top 3 correlations:** (fill in after running)"),

        md("## 14. Scatter Plots"),
        code(
            "fig, axes = plt.subplots(1, 2, figsize=(13, 5))\n\n"
            "axes[0].scatter(df['T2M'], df['RH2M'], alpha=0.2, s=8, color='teal')\n"
            f"axes[0].set_title('{country} — T2M vs RH2M')\n"
            "axes[0].set_xlabel('T2M (°C)'); axes[0].set_ylabel('RH2M (%)')\n\n"
            "axes[1].scatter(df['T2M_RANGE'], df['WS2M'], alpha=0.2, s=8, color='darkorange')\n"
            f"axes[1].set_title('{country} — T2M_RANGE vs WS2M')\n"
            "axes[1].set_xlabel('T2M_RANGE (°C)'); axes[1].set_ylabel('WS2M (m/s)')\n\n"
            "plt.tight_layout(); plt.show()"
        ),

        md("## 15. Precipitation Histogram"),
        code(
            "fig, ax = plt.subplots(figsize=(8, 4))\n"
            "ax.hist(df['PRECTOTCORR'].dropna(), bins=30, color='steelblue', edgecolor='white')\n"
            "ax.set_yscale('log')\n"
            f"ax.set_title('{country} — Precipitation Distribution')\n"
            "ax.set_xlabel('PRECTOTCORR (mm)'); ax.set_ylabel('Frequency (log)')\n"
            "plt.tight_layout(); plt.show()"
        ),

        md("## 16. Bubble Chart: T2M vs RH2M (size = WS2M)"),
        code(
            "sample = df.dropna(subset=['T2M', 'RH2M', 'WS2M'])\n"
            "if len(sample) > 500:\n"
            "    sample = sample.sample(500, random_state=42)\n\n"
            "sizes = (sample['WS2M'] / sample['WS2M'].max()) * 200 + 10\n\n"
            "fig, ax = plt.subplots(figsize=(8, 5))\n"
            "sc = ax.scatter(sample['T2M'], sample['RH2M'], s=sizes,\n"
            "                c=sample['WS2M'], cmap='YlOrRd', alpha=0.5)\n"
            "fig.colorbar(sc, ax=ax, label='WS2M (m/s)')\n"
            f"ax.set_title('{country} — T2M vs RH2M (bubble = wind speed)')\n"
            "ax.set_xlabel('T2M (°C)'); ax.set_ylabel('RH2M (%)')\n"
            "plt.tight_layout(); plt.show()"
        ),
    ]

    return {
        "nbformat": 4, "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11.0"},
        },
        "cells": cells,
    }


if __name__ == "__main__":
    os.makedirs("notebooks", exist_ok=True)
    for country in COUNTRIES:
        nb = eda_notebook(country)
        path = f"notebooks/{country.lower()}_eda.ipynb"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(nb, f, indent=1)
        print(f"Created: {path}")
