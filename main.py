"""Lahore Rainfall and Climate Data Analysis - run this file.

Usage:
    python main.py                 download fresh data, then analyse
    python main.py --skip-fetch    reuse the CSV files already in data/raw
"""
import argparse

import pandas as pd

import analysis
import config
import data_cleaning
import data_fetch
import visualization


def build_report(df, clean_report, forecast_df):
    annual = analysis.annual_rainfall(df)
    slope, _ = analysis.rainfall_trend(annual)
    monthly = analysis.monthly_average_rainfall(df)
    seasons = analysis.seasonal_rainfall(df)
    top_days = analysis.top_extreme_days(df)
    rp = analysis.return_periods(analysis.annual_maximum_daily(df))
    heavy = analysis.heavy_rain_days_per_year(df)

    wettest_year = annual.idxmax()
    driest_year = annual.idxmin()
    direction = "increasing" if slope > 0 else "decreasing"
    monsoon_share = seasons.get("Monsoon", 0) / seasons.sum() * 100

    lines = [
        f"{config.CITY.upper()} RAINFALL AND CLIMATE ANALYSIS - INSIGHTS REPORT",
        "=" * 60,
        f"Period analysed : {df['date'].min().date()} to {df['date'].max().date()}",
        f"Total days      : {len(df)}",
        "",
        "DATA CLEANING SUMMARY",
        "-" * 60,
        f"Rows before cleaning      : {clean_report['rows_before']}",
        f"Duplicates removed        : {clean_report['duplicates_removed']}",
        f"Missing temperature values: {clean_report['missing_temperature']}",
        f"Missing rainfall values   : {clean_report['missing_rainfall']}",
        f"Invalid rows removed      : {clean_report['invalid_rows_removed']}",
        f"Rows after cleaning       : {clean_report['rows_after']}",
        "",
        "KEY FINDINGS",
        "-" * 60,
        f"1. Average annual rainfall: {annual.mean():.1f} mm",
        f"2. Wettest year: {wettest_year} ({annual.max():.1f} mm); "
        f"driest year: {driest_year} ({annual.min():.1f} mm)",
        f"3. Annual rainfall trend is {direction} by {abs(slope):.1f} mm per year",
        f"4. Wettest month on average: {monthly.idxmax()} ({monthly.max():.1f} mm)",
        f"5. Monsoon (Jul-Sep) brings about {monsoon_share:.0f}% of yearly rainfall",
        f"6. Highest one-day rainfall: {df['rainfall_mm'].max():.1f} mm on "
        f"{df.loc[df['rainfall_mm'].idxmax(), 'date'].date()}",
        f"7. Average heavy rainfall days (>= {config.HEAVY_RAIN_MM:.0f} mm) per year: {heavy.mean():.1f}",
        "",
        "TOP 10 WETTEST DAYS",
        "-" * 60,
        top_days.to_string(index=False),
        "",
        "ANNUAL MAXIMUM DAILY RAINFALL AND RETURN PERIOD (top 5)",
        "-" * 60,
        rp[["year", "rainfall_mm", "return_period_years"]].head(5).to_string(index=False),
        "",
        "ENGINEERING RECOMMENDATIONS",
        "-" * 60,
        "- Drainage design should use extreme one-day rainfall values and return periods,",
        "  not average rainfall, because short heavy storms cause urban flooding.",
        "- The monsoon months (Jul-Sep) need the highest drainage capacity and",
        "  pre-monsoon maintenance of drains.",
        "- Rainfall records should be updated regularly so design values stay current.",
    ]
    if forecast_df is not None:
        lines += ["", "LIVE 7-DAY FORECAST", "-" * 60,
                  forecast_df.to_string(index=False)]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Lahore rainfall data analysis")
    parser.add_argument("--skip-fetch", action="store_true",
                        help="use the saved CSV files instead of downloading")
    args = parser.parse_args()

    # Step 1: get data
    if args.skip_fetch:
        print("[1/4] Loading saved raw data...")
        raw_df = pd.read_csv(config.RAW_DATA_PATH)
    else:
        print("[1/4] Downloading historical data from Open-Meteo API...")
        raw_df = data_fetch.fetch_historical()

    forecast_df = None
    try:
        if args.skip_fetch and config.FORECAST_PATH.exists():
            forecast_df = pd.read_csv(config.FORECAST_PATH, parse_dates=["date"])
        elif not args.skip_fetch:
            forecast_df = data_fetch.fetch_forecast()
    except Exception as error:  # the forecast is optional, do not stop the project
        print(f"      Forecast not available: {error}")
    print(f"      {len(raw_df)} rows loaded")

    # Step 2: clean
    print("[2/4] Cleaning data...")
    df, clean_report = data_cleaning.clean_data(raw_df)
    print(f"      {clean_report['rows_after']} clean rows saved")

    # Step 3: analyse and write report
    print("[3/4] Analysing data...")
    report_text = build_report(df, clean_report, forecast_df)
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    config.REPORT_PATH.write_text(report_text, encoding="utf-8")

    # Step 4: charts
    print("[4/4] Creating charts and dashboard...")
    paths = visualization.create_all_charts(df, forecast_df)
    print(f"      {len(paths)} charts saved in {config.CHARTS_DIR}")
    print(f"\nDone. Read the findings in {config.REPORT_PATH}")


if __name__ == "__main__":
    main()
