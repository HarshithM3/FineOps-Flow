
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "cleaned_cloud_billing.csv"

df = pd.read_csv(DATA_PATH)

df["Date"] = pd.to_datetime(df["Date"])

# Calculate daily cloud spending
daily_cost = (
    df.groupby("Date")["Cost_USD"]
    .sum()
    .sort_index()
)

# Calculate average daily spending
average_daily_cost = daily_cost.mean()

# Forecast next 7 days
last_date = daily_cost.index.max()

forecast_dates = pd.date_range(
    start=last_date + pd.Timedelta(days=1),
    periods=7
)

forecast = pd.DataFrame({
    "Forecast_Date": forecast_dates,
    "Forecast_Cost_USD": round(average_daily_cost, 2)
})

# Save forecast report
REPORT_DIR = BASE_DIR / "reports" / "forecasting"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

forecast.to_csv(
    REPORT_DIR / "cloud_cost_forecast.csv",
    index=False
)

print("CLOUD COST FORECAST")
print(forecast.to_string(index=False))

print("\nAverage Daily Cost: $", round(average_daily_cost, 2))
print("Estimated Next 7 Days: $", round(average_daily_cost * 7, 2))

print("\nReport saved:", REPORT_DIR)
