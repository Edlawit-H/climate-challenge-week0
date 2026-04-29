import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

COUNTRY_COLORS = {
    "Ethiopia": "#E63946",
    "Kenya":    "#2A9D8F",
    "Sudan":    "#E9C46A",
    "Tanzania": "#264653",
    "Nigeria":  "#F4A261",
}


def plot_temperature_trends(df_all):
    fig, ax = plt.subplots(figsize=(13, 6))

    for country, group in df_all.groupby("Country"):
        monthly = group.set_index("Date")["T2M"].resample("ME").mean().reset_index()
        ax.plot(monthly["Date"], monthly["T2M"],
                label=country, color=COUNTRY_COLORS.get(country, "gray"), linewidth=1.8)

    ax.set_title("Monthly Average Temperature by Country (2015–2026)")
    ax.set_xlabel("Date")
    ax.set_ylabel("T2M (°C)")
    ax.legend(title="Country")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_precipitation_boxplots(df_all):
    countries = sorted(df_all["Country"].unique())
    data = [df_all[df_all["Country"] == c]["PRECTOTCORR"].dropna().values for c in countries]
    colors = [COUNTRY_COLORS.get(c, "gray") for c in countries]

    fig, ax = plt.subplots(figsize=(10, 6))
    bp = ax.boxplot(data, labels=countries, patch_artist=True)
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax.set_title("Daily Precipitation Distribution by Country")
    ax.set_xlabel("Country")
    ax.set_ylabel("PRECTOTCORR (mm)")
    ax.grid(True, alpha=0.3, axis="y")
    fig.tight_layout()
    return fig


def count_extreme_heat_days(df_all):
    heat = df_all[df_all["T2M_MAX"] > 35]
    yearly = heat.groupby(["Country", "YEAR"]).size().reset_index(name="extreme_heat_days")
    totals = yearly.groupby("Country")["extreme_heat_days"].sum().reset_index(name="total_extreme_heat_days")
    result = yearly.merge(totals, on="Country")
    return result.sort_values("total_extreme_heat_days", ascending=False).reset_index(drop=True)


def count_consecutive_dry_days(df_all):
    records = []
    for country, cdf in df_all.groupby("Country"):
        cdf = cdf.sort_values("Date")
        for year, ydf in cdf.groupby("YEAR"):
            max_streak = current = 0
            for val in ydf["PRECTOTCORR"]:
                if pd.isna(val) or val < 1.0:
                    current += 1
                    max_streak = max(max_streak, current)
                else:
                    current = 0
            records.append({"Country": country, "YEAR": year, "max_consecutive_dry_days": max_streak})

    result = pd.DataFrame(records)
    avg = result.groupby("Country")["max_consecutive_dry_days"].mean().reset_index(name="avg_max_consecutive_dry_days")
    result = result.merge(avg, on="Country")
    return result.sort_values("avg_max_consecutive_dry_days", ascending=False).reset_index(drop=True)


def run_kruskal_wallis(df_all):
    groups = [df_all[df_all["Country"] == c]["T2M"].dropna().values
              for c in df_all["Country"].unique()]
    h, p = stats.kruskal(*groups)
    significant = p < 0.05
    return {
        "statistic": round(float(h), 4),
        "p_value": round(float(p), 6),
        "significant": significant,
        "interpretation": (
            f"Differences are {'significant' if significant else 'NOT significant'} "
            f"(H={h:.2f}, p={p:.4f})"
        ),
    }


def summary_statistics(df_all):
    return (
        df_all.groupby("Country")[["T2M", "PRECTOTCORR"]]
        .agg(["mean", "median", "std"])
        .round(2)
    )
