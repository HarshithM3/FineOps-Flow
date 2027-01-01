
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "cleaned_cloud_billing.csv"
FORECAST_PATH = BASE_DIR / "reports" / "forecasting" / "cloud_cost_forecast.csv"

df = pd.read_csv(DATA_PATH)
forecast = pd.read_csv(FORECAST_PATH)

df["Date"] = pd.to_datetime(df["Date"])
forecast["Forecast_Date"] = pd.to_datetime(forecast["Forecast_Date"])

daily_cost = df.groupby("Date")["Cost_USD"].sum().reset_index()

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=daily_cost["Date"],
    y=daily_cost["Cost_USD"],
    mode="lines+markers",
    name="Actual Cloud Cost"
))

fig.add_trace(go.Scatter(
    x=forecast["Forecast_Date"],
    y=forecast["Forecast_Cost_USD"],
    mode="lines+markers",
    name="Forecast Cloud Cost",
    line=dict(dash="dash")
))

fig.update_layout(
    title="Cloud Cost: Actual vs Forecast",
    xaxis_title="Date",
    yaxis_title="Cost (USD)",
    template="plotly_white"
)

REPORT_DIR = BASE_DIR / "visualizations"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

fig.write_html(REPORT_DIR / "cloud_cost_forecast.html")

print("Forecast visualization created successfully!")
print("Saved in:", REPORT_DIR / "cloud_cost_forecast.html")
