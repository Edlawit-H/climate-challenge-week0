import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np


def plot_monthly_avg_temperature(df, country):
    monthly = df.set_index("Date")["T2M"].resample("ME").mean().reset_index()

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(monthly["Date"], monthly["T2M"], color="tomato", linewidth=1.5)

    warmest = monthly.loc[monthly["T2M"].idxmax()]
    coolest = monthly.loc[monthly["T2M"].idxmin()]
    ax.annotate(f"Warmest\n{warmest['T2M']:.1f}°C",
                xy=(warmest["Date"], warmest["T2M"]),
                xytext=(10, 10), textcoords="offset points",
                fontsize=8, color="red",
                arrowprops=dict(arrowstyle="->", color="red"))
    ax.annotate(f"Coolest\n{coolest['T2M']:.1f}°C",
                xy=(coolest["Date"], coolest["T2M"]),
                xytext=(10, -20), textcoords="offset points",
                fontsize=8, color="blue",
                arrowprops=dict(arrowstyle="->", color="blue"))

    ax.set_title(f"{country} — Monthly Average Temperature")
    ax.set_xlabel("Date")
    ax.set_ylabel("Temperature (°C)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_monthly_total_precipitation(df, country):
    monthly = df.set_index("Date")["PRECTOTCORR"].resample("ME").sum().reset_index()

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(monthly["Date"], monthly["PRECTOTCORR"], color="steelblue", width=20, alpha=0.8)

    for _, row in monthly.nlargest(3, "PRECTOTCORR").iterrows():
        ax.annotate(f"{row['PRECTOTCORR']:.0f}mm",
                    xy=(row["Date"], row["PRECTOTCORR"]),
                    xytext=(0, 5), textcoords="offset points",
                    ha="center", fontsize=7, color="navy")

    ax.set_title(f"{country} — Monthly Total Precipitation")
    ax.set_xlabel("Date")
    ax.set_ylabel("Precipitation (mm)")
    ax.grid(True, alpha=0.3, axis="y")
    fig.tight_layout()
    return fig


def plot_correlation_heatmap(df, country):
    exclude = ["YEAR", "DOY", "Month"]
    num_cols = [c for c in df.select_dtypes(include=[np.number]).columns if c not in exclude]
    corr = df[num_cols].corr()

    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r",
                vmin=-1, vmax=1, center=0, ax=ax, linewidths=0.5)
    ax.set_title(f"{country} — Correlation Heatmap")
    fig.tight_layout()
    return fig


def plot_scatter_t2m_rh2m(df, country):
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(df["T2M"], df["RH2M"], alpha=0.3, s=10, color="teal")
    ax.set_title(f"{country} — Temperature vs Humidity")
    ax.set_xlabel("T2M (°C)")
    ax.set_ylabel("RH2M (%)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_scatter_t2m_range_ws2m(df, country):
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(df["T2M_RANGE"], df["WS2M"], alpha=0.3, s=10, color="darkorange")
    ax.set_title(f"{country} — Temp Range vs Wind Speed")
    ax.set_xlabel("T2M_RANGE (°C)")
    ax.set_ylabel("WS2M (m/s)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_precipitation_histogram(df, country):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(df["PRECTOTCORR"].dropna(), bins=30,
            color="steelblue", edgecolor="white", alpha=0.8)
    ax.set_title(f"{country} — Precipitation Distribution")
    ax.set_xlabel("PRECTOTCORR (mm)")
    ax.set_ylabel("Frequency")
    ax.set_yscale("log")
    ax.grid(True, alpha=0.3, axis="y")
    fig.tight_layout()
    return fig


def plot_bubble_chart(df, country):
    sample = df.dropna(subset=["T2M", "RH2M", "WS2M"])
    if len(sample) > 500:
        sample = sample.sample(500, random_state=42)

    sizes = (sample["WS2M"] / sample["WS2M"].max()) * 200 + 10

    fig, ax = plt.subplots(figsize=(9, 6))
    sc = ax.scatter(sample["T2M"], sample["RH2M"],
                    s=sizes, alpha=0.5, c=sample["WS2M"],
                    cmap="YlOrRd", edgecolors="none")
    fig.colorbar(sc, ax=ax, label="WS2M (m/s)")
    ax.set_title(f"{country} — Temp vs Humidity (bubble = Wind Speed)")
    ax.set_xlabel("T2M (°C)")
    ax.set_ylabel("RH2M (%)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig
