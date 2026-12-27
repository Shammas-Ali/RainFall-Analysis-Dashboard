"""Step 3: Statistical analysis of the cleaned data."""
import numpy as np
import pandas as pd

import config


def summary_statistics(df):
    """Basic statistics of rainfall and temperature."""
    return df[["rainfall_mm", "temp_max_c", "temp_min_c", "temp_mean_c"]].describe().round(2)


def monthly_average_rainfall(df):
    """Average rainfall total (mm) for each calendar month across all years."""
    per_month = df.groupby(["year", "month"])["rainfall_mm"].sum().reset_index()
    result = per_month.groupby("month")["rainfall_mm"].mean().round(1)
    result.index = pd.to_datetime(result.index, format="%m").strftime("%b")
    return result


def seasonal_rainfall(df):
    """Average yearly rainfall (mm) that falls in each season."""
    per_season = df.groupby(["year", "season"])["rainfall_mm"].sum().reset_index()
    return per_season.groupby("season")["rainfall_mm"].mean().round(1)


def annual_rainfall(df):
    """Total rainfall per year (only years with nearly complete data)."""
    days = df.groupby("year")["rainfall_mm"].count()
    totals = df.groupby("year")["rainfall_mm"].sum()
    return totals[days >= 360].round(1)


def rainfall_trend(annual):
    """Straight-line trend of annual rainfall. Returns slope in mm per year."""
    slope, intercept = np.polyfit(annual.index, annual.values, 1)
    return slope, intercept


def annual_maximum_daily(df):
    """Highest one-day rainfall (mm) of each year. Used in drainage design."""
    idx = df.groupby("year")["rainfall_mm"].idxmax()
    result = df.loc[idx, ["year", "date", "rainfall_mm"]].reset_index(drop=True)
    return result


def return_periods(annual_max):
    """Return period (years) of each annual maximum using the Weibull formula
    T = (n + 1) / m, where n = number of years and m = rank (1 = highest)."""
    values = annual_max.sort_values("rainfall_mm", ascending=False).reset_index(drop=True)
    n = len(values)
    values["rank"] = values.index + 1
    values["return_period_years"] = ((n + 1) / values["rank"]).round(2)
    return values


def top_extreme_days(df, count=10):
    """The wettest days in the whole record."""
    top = df.nlargest(count, "rainfall_mm")[["date", "rainfall_mm", "season"]]
    return top.reset_index(drop=True)


def heavy_rain_days_per_year(df):
    """Number of heavy rainfall days in each year."""
    return df.groupby("year")["is_heavy_rain"].sum()


def correlation_matrix(df):
    """Correlation between rainfall and temperature columns."""
    return df[["rainfall_mm", "temp_max_c", "temp_min_c", "temp_mean_c"]].corr().round(2)
