"""Step 4: Create charts and the dashboard (Matplotlib)."""
import matplotlib
matplotlib.use("Agg")  # lets charts be saved without opening a window
import matplotlib.pyplot as plt
import numpy as np

import analysis
import config

BLUE, ORANGE, RED, GREEN = "#1f77b4", "#ff7f0e", "#d62728", "#2ca02c"


def _save(fig, name):
    config.CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    path = config.CHARTS_DIR / name
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def _plot_monthly(ax, df):
    monthly = analysis.monthly_average_rainfall(df)
    ax.bar(monthly.index, monthly.values, color=BLUE)
    ax.set_title("Average Monthly Rainfall")
    ax.set_xlabel("Month")
    ax.set_ylabel("Rainfall (mm)")


def _plot_annual(ax, df):
    annual = analysis.annual_rainfall(df)
    slope, intercept = analysis.rainfall_trend(annual)
    ax.bar(annual.index, annual.values, color=BLUE, label="Annual rainfall")
    ax.plot(annual.index, slope * annual.index + intercept, color=RED,
            linewidth=2, label=f"Trend ({slope:+.1f} mm/year)")
    ax.set_title("Annual Rainfall and Trend")
    ax.set_xlabel("Year")
    ax.set_ylabel("Rainfall (mm)")
    ax.legend()


def _plot_seasons(ax, df):
    seasons = analysis.seasonal_rainfall(df)
    order = [s for s in ["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"] if s in seasons.index]
    seasons = seasons[order]
    ax.pie(seasons.values, labels=seasons.index, autopct="%1.1f%%", startangle=90,
           colors=[BLUE, ORANGE, GREEN, RED][:len(seasons)])
    ax.set_title("Share of Yearly Rainfall by Season")


def _plot_return_period(ax, df):
    rp = analysis.return_periods(analysis.annual_maximum_daily(df))
    ax.scatter(rp["return_period_years"], rp["rainfall_mm"], color=RED)
    ax.set_xscale("log")
    ax.set_title("Annual Maximum Daily Rainfall vs Return Period")
    ax.set_xlabel("Return period (years, log scale)")
    ax.set_ylabel("Maximum daily rainfall (mm)")
    ax.grid(True, alpha=0.3)


def chart_monthly_rainfall(df):
    fig, ax = plt.subplots(figsize=(8, 5))
    _plot_monthly(ax, df)
    return _save(fig, "01_monthly_rainfall.png")


def chart_annual_trend(df):
    fig, ax = plt.subplots(figsize=(10, 5))
    _plot_annual(ax, df)
    return _save(fig, "02_annual_rainfall_trend.png")


def chart_seasonal_pie(df):
    fig, ax = plt.subplots(figsize=(6, 6))
    _plot_seasons(ax, df)
    return _save(fig, "03_seasonal_share.png")


def chart_return_period(df):
    fig, ax = plt.subplots(figsize=(8, 5))
    _plot_return_period(ax, df)
    return _save(fig, "04_return_period.png")


def chart_monsoon_boxplot(df):
    monsoon = df[df["season"] == "Monsoon"]
    monsoon = monsoon[monsoon["rainfall_mm"] >= config.RAINY_DAY_MM]
    months = ["Jul", "Aug", "Sep"]
    data = [monsoon[monsoon["month_name"] == m]["rainfall_mm"] for m in months]
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.boxplot(data)
    ax.set_xticks([1, 2, 3], months)  # works in old and new Matplotlib
    ax.set_title("Monsoon Daily Rainfall on Rainy Days")
    ax.set_xlabel("Month")
    ax.set_ylabel("Rainfall (mm)")
    return _save(fig, "05_monsoon_boxplot.png")


def chart_rainfall_histogram(df):
    rainy = df[df["rainfall_mm"] >= config.RAINY_DAY_MM]["rainfall_mm"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(rainy, bins=30, color=BLUE, edgecolor="white")
    ax.set_title("Distribution of Daily Rainfall on Rainy Days")
    ax.set_xlabel("Rainfall (mm)")
    ax.set_ylabel("Number of days")
    return _save(fig, "06_rainfall_histogram.png")


def chart_correlation_heatmap(df):
    corr = analysis.correlation_matrix(df)
    fig, ax = plt.subplots(figsize=(6, 5))
    image = ax.imshow(corr.values, cmap="coolwarm", vmin=-1, vmax=1)
    labels = ["Rainfall", "Temp max", "Temp min", "Temp mean"]
    ax.set_xticks(range(4), labels, rotation=45, ha="right")
    ax.set_yticks(range(4), labels)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, corr.values[i, j], ha="center", va="center")
    fig.colorbar(image)
    ax.set_title("Correlation Heatmap")
    return _save(fig, "07_correlation_heatmap.png")


def chart_forecast(forecast_df):
    fig, ax1 = plt.subplots(figsize=(9, 5))
    ax1.bar(forecast_df["date"].dt.strftime("%d %b"), forecast_df["rainfall_mm"], color=BLUE)
    ax1.set_ylabel("Rainfall (mm)", color=BLUE)
    ax2 = ax1.twinx()
    ax2.plot(forecast_df["date"].dt.strftime("%d %b"), forecast_df["temp_max_c"],
             color=RED, marker="o", label="Max temp")
    ax2.plot(forecast_df["date"].dt.strftime("%d %b"), forecast_df["temp_min_c"],
             color=GREEN, marker="o", label="Min temp")
    ax2.set_ylabel("Temperature (°C)")
    ax2.legend(loc="upper right")
    ax1.set_title(f"{config.CITY} 7-Day Live Forecast")
    return _save(fig, "08_live_forecast.png")


def dashboard(df):
    """One page that combines the four most important charts."""
    fig, axes = plt.subplots(2, 2, figsize=(15, 11))
    _plot_monthly(axes[0, 0], df)
    _plot_annual(axes[0, 1], df)
    _plot_seasons(axes[1, 0], df)
    _plot_return_period(axes[1, 1], df)
    fig.suptitle(f"{config.CITY} Rainfall Analysis Dashboard "
                 f"({df['year'].min()}-{df['year'].max()})", fontsize=18, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    return _save(fig, "00_dashboard.png")


def create_all_charts(df, forecast_df=None):
    paths = [
        dashboard(df),
        chart_monthly_rainfall(df),
        chart_annual_trend(df),
        chart_seasonal_pie(df),
        chart_return_period(df),
        chart_monsoon_boxplot(df),
        chart_rainfall_histogram(df),
        chart_correlation_heatmap(df),
    ]
    if forecast_df is not None:
        paths.append(chart_forecast(forecast_df))
    return paths
