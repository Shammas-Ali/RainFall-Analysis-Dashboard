"""Run with:   streamlit run dashboard.py"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pygments.styles.rainbow_dash import WHITE

import analysis
import config
import data_cleaning
import data_fetch

st.set_page_config(page_title=f"{config.CITY} Rainfall Dashboard",
                   page_icon="🌧️", layout="wide")

NAVY, WHITE, BLUE, LIGHT, ORANGE, RED, GREEN = "#0b2545","#FFFFFF", "#1f77b4", "#8ecae6", "#fb8500", "#d62828", "#2a9d8f"

st.markdown("""
<style>
.block-container {padding-top: 1.2rem;}
.banner {background: linear-gradient(90deg, #0b2545 0%, #13518a 100%);
         padding: 22px 28px; border-radius: 14px; color: white; margin-bottom: 18px;}
.banner h1 {margin: 0; font-size: 30px; color: white;}
.banner p {margin: 4px 0 0 0; color: #cfe3f5; font-size: 15px;}
.kpi {background: #8aa8c2 ; border-radius: 12px; padding: 16px 18px;}
.kpi .label {font-size: 13px; color: #0b2545; text-transform: uppercase; letter-spacing: .5px;}
.kpi .value {font-size: 28px; font-weight: 700; color: #0b2545; line-height: 1.2;}
.kpi .note {font-size: 12px; color: #0b2545;}
.section {font-size: 20px; font-weight: 600; color: white; margin: 8px 0 2px 0;}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading data...")
def load_data():
    """Load the cleaned CSV. If it does not exist yet, download and clean the data."""
    if not config.CLEAN_DATA_PATH.exists():
        raw = data_fetch.fetch_historical()
        clean, _ = data_cleaning.clean_data(raw)
        return clean
    return pd.read_csv(config.CLEAN_DATA_PATH, parse_dates=["date"])


@st.cache_data(show_spinner="Fetching live forecast...", ttl=3600)
def load_forecast():
    return data_fetch.fetch_forecast()


def kpi(label, value, note=""):
    return (f'<div class="kpi"><div class="label">{label}</div>'
            f'<div class="value">{value}</div><div class="note">{note}</div></div>')


def style(fig, height=380):
    fig.update_layout(template="plotly_white", height=height,
                      margin=dict(l=10, r=10, t=50, b=10),
                      title_font=dict(size=16, color=WHITE),
                      legend=dict(orientation="h", y=-0.2))
    return fig


# ---------------------------------------------------------------- data
data = load_data()

st.sidebar.title("🌧️ Filters")
min_year, max_year = int(data["year"].min()), int(data["year"].max())
year_range = st.sidebar.slider("Year range", min_year, max_year, (min_year, max_year))
seasons = st.sidebar.multiselect(
    "Season (daily charts and tables)",
    ["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"],
    default=["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"])
st.sidebar.markdown("---")
st.sidebar.caption(f"Data: Open-Meteo API\nCity: {config.CITY}\n"
                   f"Heavy rain = {config.HEAVY_RAIN_MM:.0f} mm or more per day")

df = data[(data["year"] >= year_range[0]) & (data["year"] <= year_range[1])]
df_season = df[df["season"].isin(seasons)]

st.markdown(f"""
<div class="banner">
  <h1>{config.CITY} Rainfall and Climate Analysis Dashboard</h1>
  <p>Daily weather data {year_range[0]} to {year_range[1]} &nbsp;|&nbsp;
     Supporting drainage and flood-risk understanding &nbsp;|&nbsp</p>
</div>
""", unsafe_allow_html=True)

if df.empty:
    st.warning("No data for the selected years.")
    st.stop()

annual = analysis.annual_rainfall(df)
monthly = analysis.monthly_average_rainfall(df)
season_totals = analysis.seasonal_rainfall(df)
heavy = analysis.heavy_rain_days_per_year(df)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📊 Overview", "🌦️ Rainfall Patterns", "⚠️ Extreme Events", "📡 Live Forecast", "🗂️ Data"])

# ---------------------------------------------------------------- overview
with tab1:
    c = st.columns(6)
    if len(annual) >= 2:
        slope, intercept = analysis.rainfall_trend(annual)
        trend_text = f"{slope:+.1f} mm/yr"
        trend_note = "increasing" if slope > 0 else "decreasing"
    else:
        slope, intercept, trend_text, trend_note = 0, 0, "n/a", ""
    peak = df.loc[df["rainfall_mm"].idxmax()]
    monsoon_share = season_totals.get("Monsoon", 0) / season_totals.sum() * 100

    c[0].markdown(kpi("Avg annual rainfall", f"{annual.mean():.0f} mm" if len(annual) else "n/a",
                      "all selected years"), unsafe_allow_html=True)
    c[1].markdown(kpi("Wettest year", f"{annual.idxmax()}" if len(annual) else "n/a",
                      f"{annual.max():.0f} mm" if len(annual) else ""), unsafe_allow_html=True)
    c[2].markdown(kpi("Highest 1-day rain", f"{peak['rainfall_mm']:.1f} mm",
                      str(peak["date"].date())), unsafe_allow_html=True)
    c[3].markdown(kpi("Heavy-rain days / year", f"{heavy.mean():.1f}",
                      f">= {config.HEAVY_RAIN_MM:.0f} mm"), unsafe_allow_html=True)
    c[4].markdown(kpi("Monsoon share", f"{monsoon_share:.0f}%", "Jul to Sep"),
                  unsafe_allow_html=True)
    c[5].markdown(kpi("Rainfall trend", trend_text, trend_note), unsafe_allow_html=True)
    st.write("")

    left, right = st.columns([3, 2])
    with left:
        fig = px.bar(x=monthly.index, y=monthly.values, labels={"x": "Month", "y": "Rainfall (mm)"},
                     title="Average Monthly Rainfall", color=monthly.values,
                     color_continuous_scale="Blues")
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(style(fig), width="stretch")
    with right:
        order = [s for s in ["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"] if s in season_totals.index]
        fig = px.pie(names=order, values=season_totals[order].values, hole=0.5,
                     title="Share of Yearly Rainfall by Season",
                     color_discrete_sequence=[LIGHT, ORANGE, BLUE, GREEN])
        st.plotly_chart(style(fig), width="stretch")

    if len(annual) >= 2:
        fig = go.Figure()
        fig.add_bar(x=annual.index, y=annual.values, name="Annual rainfall", marker_color=BLUE)
        fig.add_scatter(x=annual.index, y=slope * annual.index + intercept, name="Trend",
                        line=dict(color=RED, width=3))
        fig.update_layout(title="Annual Rainfall and Trend", xaxis_title="Year", yaxis_title="Rainfall (mm)")
        st.plotly_chart(style(fig, 360), width="stretch")

# ---------------------------------------------------------------- patterns
with tab2:
    st.markdown('<div class="section">Rainfall by year and month (mm)</div>', unsafe_allow_html=True)
    pivot = df.groupby(["year", "month"])["rainfall_mm"].sum().unstack(fill_value=0)
    pivot.columns = pd.to_datetime(pivot.columns, format="%m").strftime("%b")
    fig = px.imshow(pivot, aspect="auto", color_continuous_scale="Blues",
                    labels=dict(x="Month", y="Year", color="mm"))
    st.plotly_chart(style(fig, 520), width="stretch")

    a, b = st.columns(2)
    with a:
        temp = df.groupby("month")["temp_mean_c"].mean()
        names = pd.to_datetime(temp.index, format="%m").strftime("%b")
        fig = go.Figure()
        fig.add_bar(x=monthly.index, y=monthly.values, name="Rainfall (mm)", marker_color=BLUE)
        fig.add_scatter(x=names, y=temp.values, name="Mean temp (°C)", yaxis="y2",
                        line=dict(color=ORANGE, width=3))
        fig.update_layout(title="Rainfall and Temperature by Month",
                          yaxis=dict(title="Rainfall (mm)"),
                          yaxis2=dict(title="Temperature (°C)", overlaying="y", side="right"))
        st.plotly_chart(style(fig), width="stretch")
    with b:
        monsoon = df[(df["season"] == "Monsoon") & (df["rainfall_mm"] >= config.RAINY_DAY_MM)]
        fig = px.box(monsoon, x="month_name", y="rainfall_mm", color="month_name",
                     category_orders={"month_name": ["Jul", "Aug", "Sep"]},
                     labels={"month_name": "Month", "rainfall_mm": "Rainfall (mm)"},
                     title="Monsoon Daily Rainfall on Rainy Days",
                     color_discrete_sequence=[LIGHT, BLUE, NAVY])
        fig.update_layout(showlegend=False)
        st.plotly_chart(style(fig), width="stretch")

    a, b = st.columns(2)
    with a:
        rainy = df_season[df_season["rainfall_mm"] >= config.RAINY_DAY_MM]
        fig = px.histogram(rainy, x="rainfall_mm", nbins=40, color_discrete_sequence=[BLUE],
                           labels={"rainfall_mm": "Rainfall (mm)"},
                           title="Distribution of Daily Rainfall (rainy days)")
        st.plotly_chart(style(fig), width="stretch")
    with b:
        corr = analysis.correlation_matrix(df)
        names = ["Rainfall", "Temp max", "Temp min", "Temp mean"]
        fig = px.imshow(corr.values, x=names, y=names, text_auto=True,
                        color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                        title="Correlation Heatmap")
        st.plotly_chart(style(fig), width="stretch")

# ---------------------------------------------------------------- extremes
with tab3:
    a, b = st.columns([3, 2])
    with a:
        annual_max = analysis.annual_maximum_daily(df)
        rp = analysis.return_periods(annual_max)
        fig = go.Figure()
        fig.add_scatter(x=rp["return_period_years"], y=rp["rainfall_mm"], mode="markers",
                        name="Observed annual maximum", marker=dict(color=RED, size=10),
                        text=rp["year"], hovertemplate="Year %{text}<br>%{y:.1f} mm<br>T = %{x} years")
        if len(rp) >= 3:
            fit_slope, fit_intercept = np.polyfit(np.log(rp["return_period_years"]), rp["rainfall_mm"], 1)
            t_line = np.linspace(1, 100, 200)
            fig.add_scatter(x=t_line, y=fit_slope * np.log(t_line) + fit_intercept,
                            name="Fitted line", line=dict(color=NAVY, dash="dash"))
        fig.update_xaxes(type="log", title="Return period (years, log scale)")
        fig.update_yaxes(title="Max daily rainfall (mm)")
        fig.update_layout(title="Annual Maximum Daily Rainfall vs Return Period")
        st.plotly_chart(style(fig, 420), width="stretch")
    with b:
        st.markdown('<div class="section">Design rainfall estimator</div>', unsafe_allow_html=True)
        if len(rp) >= 3:
            years_t = st.slider("Return period (years)", 2, 100, 25)
            estimate = fit_slope * np.log(years_t) + fit_intercept
            st.markdown(kpi(f"Estimated 1-day rainfall for {years_t}-year storm",
                            f"{estimate:.0f} mm", "indicative only, from a short record"),
                        unsafe_allow_html=True)
        else:
            st.info("Select at least 3 years to estimate.")

    a, b = st.columns([3, 2])
    with a:
        fig = px.bar(x=heavy.index, y=heavy.values, color_discrete_sequence=[RED],
                     labels={"x": "Year", "y": "Days"},
                     title=f"Heavy Rainfall Days per Year (>= {config.HEAVY_RAIN_MM:.0f} mm)")
        st.plotly_chart(style(fig), width="stretch")
    with b:
        st.markdown('<div class="section">Top 10 wettest days</div>', unsafe_allow_html=True)
        top = analysis.top_extreme_days(df_season) if not df_season.empty else pd.DataFrame()
        if not top.empty:
            top["date"] = top["date"].dt.date
            st.dataframe(top.rename(columns={"date": "Date", "rainfall_mm": "Rainfall (mm)",
                                             "season": "Season"}),
                         hide_index=True, width="stretch")

# ---------------------------------------------------------------- forecast
with tab4:
    st.markdown('<div class="section">Live 7-day forecast</div>', unsafe_allow_html=True)
    try:
        fc = load_forecast()
        fig = go.Figure()
        fig.add_bar(x=fc["date"], y=fc["rainfall_mm"], name="Rainfall (mm)", marker_color=BLUE)
        fig.add_scatter(x=fc["date"], y=fc["temp_max_c"], name="Max temp (°C)", yaxis="y2",
                        line=dict(color=RED, width=3))
        fig.add_scatter(x=fc["date"], y=fc["temp_min_c"], name="Min temp (°C)", yaxis="y2",
                        line=dict(color=GREEN, width=3))
        fig.update_layout(yaxis=dict(title="Rainfall (mm)"),
                          yaxis2=dict(title="Temperature (°C)", overlaying="y", side="right"))
        st.plotly_chart(style(fig, 420), width="stretch")
        st.dataframe(fc.assign(date=fc["date"].dt.date), hide_index=True, width="stretch")
    except Exception as error:
        st.info(f"Live forecast is not available right now (check internet). Details: {error}")

# ---------------------------------------------------------------- data
with tab5:
    st.markdown('<div class="section">Summary statistics</div>', unsafe_allow_html=True)
    st.dataframe(analysis.summary_statistics(df), width="stretch")
    st.markdown('<div class="section">Cleaned dataset</div>', unsafe_allow_html=True)
    st.dataframe(df.assign(date=df["date"].dt.date), width="stretch", height=380)
    st.download_button("⬇️ Download filtered data (CSV)", df.to_csv(index=False).encode("utf-8"),
                       file_name="lahore_weather_filtered.csv", mime="text/csv")

st.caption("Developed by Muhammad Shammas Naveed| Data: Open-Meteo | Tools: Python, Pandas, Plotly, Streamlit")