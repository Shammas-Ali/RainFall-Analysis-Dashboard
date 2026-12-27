"""Project settings. Change the values here to analyse another city or period."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# File locations
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "lahore_weather_raw.csv"
FORECAST_PATH = BASE_DIR / "data" / "raw" / "lahore_forecast.csv"
CLEAN_DATA_PATH = BASE_DIR / "data" / "processed" / "lahore_weather_clean.csv"
OUTPUT_DIR = BASE_DIR / "outputs"
CHARTS_DIR = OUTPUT_DIR / "charts"
REPORT_PATH = OUTPUT_DIR / "insights_report.txt"

# Location and period
CITY = "Lahore"
LATITUDE = 31.5497
LONGITUDE = 74.3436
TIMEZONE = "Asia/Karachi"
START_DATE = "2000-01-01"
END_DATE = "2025-12-31"

# Open-Meteo API (free, no API key needed)
HISTORICAL_URL = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
DAILY_VARIABLES = [
    "precipitation_sum",
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
]

# Engineering thresholds
RAINY_DAY_MM = 1.0    # a day with at least 1 mm is a rainy day
HEAVY_RAIN_MM = 50.0  # a day with at least 50 mm is a heavy rainfall day
