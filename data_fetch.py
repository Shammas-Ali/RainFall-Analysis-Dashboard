"""Step 1: Download weather data from the Open-Meteo API using requests."""
import pandas as pd
import requests

import config


def fetch_historical():
    """Download daily historical data for the city and save it as a raw CSV."""
    params = {
        "latitude": config.LATITUDE,
        "longitude": config.LONGITUDE,
        "start_date": config.START_DATE,
        "end_date": config.END_DATE,
        "daily": ",".join(config.DAILY_VARIABLES),
        "timezone": config.TIMEZONE,
    }
    response = requests.get(config.HISTORICAL_URL, params=params, timeout=120)
    response.raise_for_status()  # stop with an error if the request failed

    df = pd.DataFrame(response.json()["daily"])  # JSON -> DataFrame
    config.RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(config.RAW_DATA_PATH, index=False)
    return df


def fetch_forecast(days=7):
    """Download the live forecast for the next few days and save it."""
    params = {
        "latitude": config.LATITUDE,
        "longitude": config.LONGITUDE,
        "daily": "precipitation_sum,temperature_2m_max,temperature_2m_min",
        "timezone": config.TIMEZONE,
        "forecast_days": days,
    }
    response = requests.get(config.FORECAST_URL, params=params, timeout=60)
    response.raise_for_status()

    df = pd.DataFrame(response.json()["daily"])
    df = df.rename(columns={
        "time": "date",
        "precipitation_sum": "rainfall_mm",
        "temperature_2m_max": "temp_max_c",
        "temperature_2m_min": "temp_min_c",
    })
    df["date"] = pd.to_datetime(df["date"])
    df.to_csv(config.FORECAST_PATH, index=False)
    return df
