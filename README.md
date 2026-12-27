# Lahore Rainfall and Climate Data Analysis

A Python data analysis project that downloads daily weather data for Lahore through a
live API, cleans it, analyses rainfall patterns and extreme events, and presents the
results as charts and a dashboard. It supports drainage and flood-risk understanding,
which links data analysis with civil engineering work.

Developed during Supervised Industrial Training at NESPAK, Lahore.

## Objectives
- Collect real weather data using an API (requests)
- Clean and prepare the data (Pandas)
- Find monthly, seasonal and yearly rainfall patterns
- Identify extreme rainfall days and estimate return periods (used in drainage design)
- Visualise results with charts and a dashboard (Matplotlib)
- Show a live 7-day forecast

## Tools and Technologies
Python, Pandas, NumPy, Matplotlib, Plotly, Streamlit, Requests, Pytest, Git and GitHub, VS Code

## Data Source
Open-Meteo Historical Weather API and Forecast API (free, no API key required).
Period: 2000-01-01 to 2025-12-31. Location: Lahore (31.5497 N, 74.3436 E).

## Project Structure
```
lahore_rainfall_analysis/
├── main.py             run this file
├── config.py           settings (city, dates, file paths, thresholds)
├── data_fetch.py       step 1: download data from the API
├── data_cleaning.py    step 2: clean data and add columns
├── analysis.py         step 3: statistics and return periods
├── visualization.py    step 4: static charts and dashboard image
├── dashboard.py        interactive web dashboard (Streamlit + Plotly)
├── tests/              unit tests
├── data/raw/           downloaded data
├── data/processed/     cleaned data
└── outputs/            charts and insights report
```

## How to Run
```
git clone <your-repository-link>
cd lahore_rainfall_analysis
python -m venv venv
venv\Scripts\activate          (Windows)   or   source venv/bin/activate   (Mac/Linux)
pip install -r requirements.txt
python main.py
```
Run `python main.py --skip-fetch` to reuse already downloaded data without internet.

### Interactive dashboard (Power BI style)
After running `python main.py` once, start the dashboard:
```
streamlit run dashboard.py
```
It opens in the browser with KPI cards, year and season filters, interactive charts,
a design-rainfall estimator, a live forecast tab, and CSV download.
Run `pytest` to run the tests.

## Output
- `outputs/charts/00_dashboard.png` main dashboard
- `outputs/charts/` 8 individual charts
- `outputs/insights_report.txt` findings and recommendations
- `data/processed/lahore_weather_clean.csv` cleaned dataset

## Methodology
1. **Fetch**: daily rainfall and temperature data are downloaded as JSON and converted to a DataFrame.
2. **Clean**: duplicates removed, data types fixed, missing temperatures interpolated, rows with missing rainfall dropped, impossible values removed.
3. **Feature engineering**: year, month, season, rainy-day and heavy-rain flags.
4. **Analyse**: monthly and seasonal averages, annual totals with linear trend, annual maximum daily rainfall, return period using the Weibull formula T = (n + 1) / m.
5. **Visualise**: bar, line, pie, box plot, histogram, scatter and heatmap charts combined into a dashboard.

## Limitations
- Data comes from a reanalysis-based model, not a physical rain gauge, so values may differ from station records.
- A 26-year record is short for estimating long return periods.
- Results are for learning and should not replace formal hydrological design.

## Author
Muhammad Anas, Roll No 22CT019, BSc Civil Engineering Technology
