import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import streamlit as st
import plotly.express as px

from app.utils import COUNTRIES, COUNTRY_COLORS, load_clean_data, filter_by_year

st.set_page_config(page_title="African Climate Dashboard", page_icon="🌍", layout="wide")
st.title("🌍 African Climate Trend Analysis")
st.caption("NASA POWER data — 2015 to 2026 — five African countries")

# Sidebar
st.sidebar.header("Filters")
selected = st.sidebar.multiselect("Countries", COUNTRIES, default=COUNTRIES)
year_range = st.sidebar.slider("Year Range", 2015, 2026, (2015, 2026))
variable = st.sidebar.selectbox(
    "Variable",
    ["T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR", "RH2M", "WS2M"],
)

LABELS = {
    "T2M": "Mean Temp (°C)", "T2M_MAX": "Max Temp (°C)",
    "T2M_MIN": "Min Temp (°C)", "PRECTOTCORR": "Precipitation (mm/day)",
    "RH2M": "Humidity (%)", "WS2M": "Wind Speed (m/s)",
}

if not selected:
    st.warning("Select at least one country.")
    st.stop()

# Load data
frames = []
for country in selected:
    try:
        df = load_clean_data(country)
        frames.append(df)
    except FileNotFoundError as e:
        st.warning(str(e))

if not frames:
    st.error("No data loaded. Run the EDA notebooks first.")
    st.stop()

df_all = pd.concat(frames, ignore_index=True)
df_all = filter_by_year(df_all, year_range[0], year_range[1])

if df_all.empty:
    st.info("No data for the selected range.")
    st.stop()

# Metrics row
c1, c2, c3 = st.columns(3)
c1.metric("Records", f"{len(df_all):,}")
c2.metric("Avg Temp", f"{df_all['T2M'].mean():.1f} °C")
c3.metric("Avg Rain", f"{df_all['PRECTOTCORR'].mean():.1f} mm/day")

st.divider()

# Temperature / variable trend
st.subheader(f"{LABELS[variable]} Trend")
monthly = (
    df_all.groupby(["Country", "YEAR", "Month"])[variable]
    .mean().reset_index()
)
monthly["Date"] = pd.to_datetime(
    monthly["YEAR"].astype(str) + "-" + monthly["Month"].astype(str) + "-01"
)
fig1 = px.line(
    monthly, x="Date", y=variable, color="Country",
    color_discrete_map=COUNTRY_COLORS,
    labels={"Date": "Date", variable: LABELS[variable]},
)
st.plotly_chart(fig1, use_container_width=True)

st.divider()

# Precipitation boxplot
st.subheader("Precipitation Distribution")
fig2 = px.box(
    df_all, x="Country", y="PRECTOTCORR", color="Country",
    color_discrete_map=COUNTRY_COLORS,
    labels={"PRECTOTCORR": "mm/day"},
    points=False,
)
fig2.update_layout(showlegend=False)
st.plotly_chart(fig2, use_container_width=True)

st.divider()

# Extreme heat days
st.subheader("Extreme Heat Days per Year (T2M_MAX > 35°C)")
heat = df_all[df_all["T2M_MAX"] > 35].groupby(["Country", "YEAR"]).size().reset_index(name="days")
if not heat.empty:
    fig3 = px.bar(
        heat, x="YEAR", y="days", color="Country",
        color_discrete_map=COUNTRY_COLORS, barmode="group",
        labels={"YEAR": "Year", "days": "Days"},
    )
    st.plotly_chart(fig3, use_container_width=True)
else:
    st.info("No extreme heat days in the selected range.")
