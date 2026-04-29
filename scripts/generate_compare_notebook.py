"""
Run this to regenerate the compare_countries notebook:
    python scripts/generate_compare_notebook.py
"""

import json, os


def md(source):
    return {"cell_type": "markdown", "metadata": {}, "source": source}


def code(source):
    return {"cell_type": "code", "execution_count": None,
            "metadata": {}, "outputs": [], "source": source}


def compare_notebook():
    cells = [
        md("# Cross-Country Climate Comparison\nAll 5 countries — 2015 to 2026"),

        md("## 1. Imports"),
        code(
            "import sys\n"
            "sys.path.insert(0, '..')\n\n"
            "import numpy as np\n"
            "import pandas as pd\n"
            "import matplotlib.pyplot as plt\n"
            "import seaborn as sns\n"
            "from scipy import stats\n\n"
            "plt.style.use('seaborn-v0_8-whitegrid')\n\n"
            "COUNTRIES = ['Ethiopia', 'Kenya', 'Sudan', 'Tanzania', 'Nigeria']\n"
            "COLORS = {\n"
            "    'Ethiopia': '#E63946', 'Kenya': '#2A9D8F',\n"
            "    'Sudan': '#E9C46A', 'Tanzania': '#264653', 'Nigeria': '#F4A261'\n"
            "}"
        ),

        md("## 2. Load All Cleaned Data"),
        code(
            "frames = []\n"
            "for country in COUNTRIES:\n"
            "    df = pd.read_csv(f'../data/{country.lower()}_clean.csv', parse_dates=['Date'])\n"
            "    frames.append(df)\n"
            "    print(f'{country}: {len(df):,} rows')\n\n"
            "df_all = pd.concat(frames, ignore_index=True)\n"
            "print(f'\\nTotal: {df_all.shape}')"
        ),

        md("## 3. Temperature Trend Comparison"),
        code(
            "fig, ax = plt.subplots(figsize=(13, 5))\n\n"
            "for country, group in df_all.groupby('Country'):\n"
            "    monthly = group.set_index('Date')['T2M'].resample('ME').mean().reset_index()\n"
            "    ax.plot(monthly['Date'], monthly['T2M'],\n"
            "            label=country, color=COLORS[country], linewidth=1.8)\n\n"
            "ax.set_title('Monthly Average Temperature by Country (2015–2026)')\n"
            "ax.set_xlabel('Date'); ax.set_ylabel('T2M (°C)')\n"
            "ax.legend(title='Country')\n"
            "plt.tight_layout(); plt.show()"
        ),

        md("**Temperature summary table:**"),
        code(
            "df_all.groupby('Country')['T2M']\n"
            "    .agg(['mean', 'median', 'std'])\n"
            "    .round(2)\n"
            "    .rename(columns={'mean': 'Mean °C', 'median': 'Median °C', 'std': 'Std Dev'})\n"
            "    .sort_values('Mean °C', ascending=False)"
        ),

        md("## 4. Precipitation Variability"),
        code(
            "countries = sorted(df_all['Country'].unique())\n"
            "data = [df_all[df_all['Country'] == c]['PRECTOTCORR'].dropna().values for c in countries]\n"
            "colors = [COLORS[c] for c in countries]\n\n"
            "fig, ax = plt.subplots(figsize=(10, 5))\n"
            "bp = ax.boxplot(data, labels=countries, patch_artist=True)\n"
            "for patch, color in zip(bp['boxes'], colors):\n"
            "    patch.set_facecolor(color); patch.set_alpha(0.7)\n\n"
            "ax.set_title('Daily Precipitation by Country')\n"
            "ax.set_ylabel('PRECTOTCORR (mm)')\n"
            "plt.tight_layout(); plt.show()"
        ),

        md("**Precipitation summary table:**"),
        code(
            "df_all.groupby('Country')['PRECTOTCORR']\n"
            "    .agg(['mean', 'median', 'std'])\n"
            "    .round(2)\n"
            "    .rename(columns={'mean': 'Mean mm', 'median': 'Median mm', 'std': 'Std Dev'})\n"
            "    .sort_values('Std Dev', ascending=False)"
        ),

        md("## 5. Extreme Heat Days (T2M_MAX > 35°C)"),
        code(
            "heat = df_all[df_all['T2M_MAX'] > 35]\n"
            "heat_yearly = heat.groupby(['Country', 'YEAR']).size().reset_index(name='heat_days')\n"
            "heat_total = heat_yearly.groupby('Country')['heat_days'].sum().reset_index(name='total')\n"
            "heat_total = heat_total.sort_values('total', ascending=False)\n\n"
            "fig, ax = plt.subplots(figsize=(8, 4))\n"
            "ax.bar(heat_total['Country'], heat_total['total'],\n"
            "       color=[COLORS[c] for c in heat_total['Country']])\n"
            "ax.set_title('Total Extreme Heat Days 2015–2026 (T2M_MAX > 35°C)')\n"
            "ax.set_ylabel('Days')\n"
            "plt.tight_layout(); plt.show()\n\n"
            "print(heat_total.to_string(index=False))"
        ),

        md("## 6. Consecutive Dry Days (PRECTOTCORR < 1mm)"),
        code(
            "records = []\n"
            "for country, cdf in df_all.groupby('Country'):\n"
            "    cdf = cdf.sort_values('Date')\n"
            "    for year, ydf in cdf.groupby('YEAR'):\n"
            "        max_streak = current = 0\n"
            "        for val in ydf['PRECTOTCORR']:\n"
            "            if pd.isna(val) or val < 1.0:\n"
            "                current += 1\n"
            "                max_streak = max(max_streak, current)\n"
            "            else:\n"
            "                current = 0\n"
            "        records.append({'Country': country, 'YEAR': year, 'max_dry': max_streak})\n\n"
            "dry_df = pd.DataFrame(records)\n"
            "avg_dry = dry_df.groupby('Country')['max_dry'].mean().reset_index(name='avg_max_dry')\n"
            "avg_dry = avg_dry.sort_values('avg_max_dry', ascending=False)\n\n"
            "fig, ax = plt.subplots(figsize=(8, 4))\n"
            "ax.bar(avg_dry['Country'], avg_dry['avg_max_dry'],\n"
            "       color=[COLORS[c] for c in avg_dry['Country']])\n"
            "ax.set_title('Average Max Consecutive Dry Days per Year')\n"
            "ax.set_ylabel('Days')\n"
            "plt.tight_layout(); plt.show()\n\n"
            "print(avg_dry.to_string(index=False))"
        ),

        md("## 7. Statistical Test — Kruskal-Wallis\nAre temperature differences between countries significant?"),
        code(
            "groups = [df_all[df_all['Country'] == c]['T2M'].dropna().values for c in COUNTRIES]\n"
            "h_stat, p_value = stats.kruskal(*groups)\n\n"
            "print(f'H-statistic: {h_stat:.2f}')\n"
            "print(f'p-value: {p_value:.6f}')\n"
            "if p_value < 0.05:\n"
            "    print('Result: Differences are statistically significant (p < 0.05)')\n"
            "else:\n"
            "    print('Result: Differences are NOT statistically significant')"
        ),

        md("## 8. Vulnerability Ranking"),
        code(
            "# Normalize heat and dry day scores to [0, 1]\n"
            "heat_scores = heat_total.rename(columns={'total': 'heat_days'})\n"
            "dry_scores = avg_dry.rename(columns={'avg_max_dry': 'dry_days'})\n\n"
            "vuln = heat_scores.merge(dry_scores, on='Country')\n"
            "vuln['heat_norm'] = vuln['heat_days'] / vuln['heat_days'].max()\n"
            "vuln['dry_norm'] = vuln['dry_days'] / vuln['dry_days'].max()\n"
            "vuln['score'] = (0.5 * vuln['heat_norm'] + 0.5 * vuln['dry_norm']).round(3)\n"
            "vuln = vuln.sort_values('score', ascending=False).reset_index(drop=True)\n"
            "vuln['Rank'] = vuln.index + 1\n\n"
            "print('Climate Vulnerability Ranking:')\n"
            "vuln[['Rank', 'Country', 'heat_days', 'dry_days', 'score']]"
        ),

        md(
            "## 9. COP32 Insights\n\n"
            "**1. Fastest warming country:** *(fill in from temperature trend chart)*\n\n"
            "**2. Most rainfall variability:** *(fill in from precipitation boxplot)*\n\n"
            "**3. Heat and drought risk:** Sudan has the most extreme heat days. "
            "Combined with long dry spells, this creates compounding climate stress.\n\n"
            "**4. Ethiopia's profile:** Ethiopia sits in the middle of the vulnerability "
            "ranking — experiencing both drought risk and erratic rainfall. As COP32 host, "
            "it has credible standing to champion adaptation finance.\n\n"
            "**5. Climate finance priority:** The most vulnerable country (Rank #1) should "
            "be Ethiopia's primary advocacy target. Africa contributes <4% of global "
            "emissions but bears a disproportionate climate burden — demanding a dedicated "
            "African Climate Adaptation Fund and loss-and-damage mechanisms at COP32."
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
    nb = compare_notebook()
    path = "notebooks/compare_countries.ipynb"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1)
    print(f"Created: {path}")
