"""Step 2: Clean the raw data and add useful columns."""
import pandas as pd

import config

SEASON_MAP = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Pre-Monsoon", 4: "Pre-Monsoon", 5: "Pre-Monsoon", 6: "Pre-Monsoon",
    7: "Monsoon", 8: "Monsoon", 9: "Monsoon",
    10: "Post-Monsoon", 11: "Post-Monsoon",
}


def clean_data(raw_df):
    """Return (clean_df, report). The report counts every problem that was fixed."""
    df = raw_df.rename(columns={
        "time": "date",
        "precipitation_sum": "rainfall_mm",
        "temperature_2m_max": "temp_max_c",
        "temperature_2m_min": "temp_min_c",
        "temperature_2m_mean": "temp_mean_c",
    }).copy()

    report = {"rows_before": len(df)}

    # Fix data types
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ["rainfall_mm", "temp_max_c", "temp_min_c", "temp_mean_c"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove duplicates and invalid dates
    report["duplicates_removed"] = int(df.duplicated(subset="date").sum())
    df = df.dropna(subset=["date"]).drop_duplicates(subset="date")
    df = df.sort_values("date").reset_index(drop=True)

    # Missing values: temperatures are filled by interpolation (gaps up to 3 days),
    # rows with missing rainfall are dropped because rainfall must not be guessed.
    report["missing_temperature"] = int(df[["temp_max_c", "temp_min_c", "temp_mean_c"]].isna().sum().sum())
    report["missing_rainfall"] = int(df["rainfall_mm"].isna().sum())
    df[["temp_max_c", "temp_min_c", "temp_mean_c"]] = df[
        ["temp_max_c", "temp_min_c", "temp_mean_c"]
    ].interpolate(limit=3)
    df = df.dropna(subset=["rainfall_mm"])

    # Remove impossible values
    invalid = (df["rainfall_mm"] < 0) | (df["temp_max_c"] < df["temp_min_c"])
    report["invalid_rows_removed"] = int(invalid.sum())
    df = df[~invalid].reset_index(drop=True)

    # New columns
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b")
    df["season"] = df["month"].map(SEASON_MAP)
    df["is_rainy_day"] = df["rainfall_mm"] >= config.RAINY_DAY_MM
    df["is_heavy_rain"] = df["rainfall_mm"] >= config.HEAVY_RAIN_MM

    report["rows_after"] = len(df)

    config.CLEAN_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(config.CLEAN_DATA_PATH, index=False)
    return df, report
