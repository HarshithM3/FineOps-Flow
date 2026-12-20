import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="FinOpsFlow | Cloud Cost Intelligence",
    page_icon="☁️",
    layout="wide"
)

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "cleaned_cloud_billing.csv"

# Dashboard styling
st.markdown("""
<style>
    .main {
        background-color: #F5F7FB;
    }
    div[data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #E5E7EB;
    }
    h1, h2, h3 {
        color: #172554;
    }
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)
    data["Date"] = pd.to_datetime(data["Date"])
    return data

st.sidebar.title("☁️ FinOpsFlow")
st.sidebar.caption("Cloud Cost Intelligence Engine")

if not DATA_FILE.exists():
    st.error(
        "Cleaned dataset not found. "
        "Please run: python src/data_cleaning.py"
    )
    st.stop()

df = load_data()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

providers = sorted(df["Cloud_Provider"].unique())
departments = sorted(df["Department"].unique())

selected_providers = st.sidebar.multiselect(
    "Cloud Provider",
    providers,
    default=providers
)

selected_departments = st.sidebar.multiselect(
    "Department",
    departments,
    default=departments
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

selected_dates = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if not selected_providers or not selected_departments:
    st.warning("Please select at least one provider and department.")
    st.stop()

if not isinstance(selected_dates, (tuple, list)) or len(selected_dates) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = selected_dates

filtered_df = df[
    (df["Cloud_Provider"].isin(selected_providers)) &
    (df["Department"].isin(selected_departments)) &
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date)
].copy()

if filtered_df.empty:
    st.warning("No records found for the selected filters.")
    st.stop()

# Dashboard heading
st.title("FinOpsFlow – Cloud Cost Intelligence")
st.markdown(
    "Monitor cloud expenditure, budget performance "
    "and resource efficiency in one place."
)

st.caption(
    f"Showing {len(filtered_df)} records | "
    f"{start_date} to {end_date}"
)

# KPI calculations
total_cost = filtered_df["Cost_USD"].sum()
total_budget = filtered_df["Budget_USD"].sum()
variance = total_cost - total_budget

active_users = filtered_df["Active_Users"].sum()
usage_hours = filtered_df["Usage_Hours"].sum()

cost_per_user = (
    total_cost / active_users if active_users > 0 else 0
)

cost_per_hour = (
    total_cost / usage_hours if usage_hours > 0 else 0
)

budget_utilization = (
    total_cost / total_budget * 100 if total_budget > 0 else 0
)

# KPI cards
st.subheader("Cloud Cost Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Cloud Cost",
    f"${total_cost:,.2f}"
)

col2.metric(
    "Total Budget",
    f"${total_budget:,.2f}"
)

col3.metric(
    "Budget Variance",
    f"${variance:,.2f}",
    delta_color="inverse"
)

col4.metric(
    "Budget Utilization",
    f"{budget_utilization:.2f}%"
)

col5, col6, col7 = st.columns(3)

col5.metric("Cloud Resources", len(filtered_df))
col6.metric("Cost per User", f"${cost_per_user:.2f}")
col7.metric("Cost per Usage Hour", f"${cost_per_hour:.2f}")

st.divider()

# Provider-wise expenditure
st.subheader("Cloud Provider Analysis")

provider_cost = filtered_df.groupby(
    "Cloud_Provider", as_index=False
)["Cost_USD"].sum()

department_cost = filtered_df.groupby(
    "Department", as_index=False
)["Cost_USD"].sum()

chart1, chart2 = st.columns(2)

with chart1:
    fig = px.pie(
        provider_cost,
        names="Cloud_Provider",
        values="Cost_USD",
        hole=0.45,
        title="Expenditure by Cloud Provider"
    )
    st.plotly_chart(fig, use_container_width=True)

with chart2:
    fig = px.bar(
        department_cost,
        x="Department",
        y="Cost_USD",
        color="Department",
        title="Department-wise Expenditure",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)

# Daily expenditure
st.subheader("Cloud Spending Trends")

daily_cost = filtered_df.groupby(
    "Date", as_index=False
)["Cost_USD"].sum()

fig = px.line(
    daily_cost,
    x="Date",
    y="Cost_USD",
    markers=True,
    title="Daily Cloud Expenditure"
)

st.plotly_chart(fig, use_container_width=True)

# Budget comparison
st.subheader("Budget Performance")

budget_data = filtered_df.groupby(
    "Department", as_index=False
)[["Cost_USD", "Budget_USD"]].sum()

fig = px.bar(
    budget_data,
    x="Department",
    y=["Cost_USD", "Budget_USD"],
    barmode="group",
    title="Actual Cost vs Allocated Budget"
)

st.plotly_chart(fig, use_container_width=True)

# Resource utilization
st.subheader("Resource Efficiency Analysis")

fig = px.scatter(
    filtered_df,
    x="Utilization_Percent",
    y="Cost_USD",
    color="Cloud_Provider",
    hover_name="Resource_ID",
    hover_data=["Service", "Department"],
    title="Resource Utilization vs Cloud Cost"
)

fig.add_vline(
    x=40,
    line_dash="dash",
    annotation_text="Low utilization threshold"
)

st.plotly_chart(fig, use_container_width=True)

# Unit economics
st.subheader("Unit Economics")

economics = filtered_df.groupby(
    "Cloud_Provider"
).agg(
    Total_Cost=("Cost_USD", "sum"),
    Active_User_Count=("Active_Users", "sum"),
    Usage_Hours=("Usage_Hours", "sum")
).reset_index()

economics["Cost_Per_User"] = (
    economics["Total_Cost"] /
    economics["Active_User_Count"].replace(0, float("nan"))
).round(2)

economics["Cost_Per_Hour"] = (
    economics["Total_Cost"] /
    economics["Usage_Hours"].replace(0, float("nan"))
).round(2)

st.dataframe(
    economics,
    use_container_width=True,
    hide_index=True
)

# Optimization recommendations
st.subheader("Cost Optimization Opportunities")

recommendations = filtered_df.copy()

def suggest_action(row):
    if row["Utilization_Percent"] < 40:
        return "Review resource sizing"
    elif row["Cost_USD"] > row["Budget_USD"]:
        return "Investigate budget overrun"
    elif row["Utilization_Percent"] >= 90:
        return "Monitor resource capacity"
    else:
        return "Continue monitoring"

recommendations["Recommendation"] = recommendations.apply(
    suggest_action,
    axis=1
)

opportunities = recommendations[
    recommendations["Utilization_Percent"] < 40
]

if not opportunities.empty:
    st.warning(
        f"{len(opportunities)} potentially underutilized "
        "resources require review."
    )
else:
    st.success("No low-utilization resources found in this selection.")

st.dataframe(
    recommendations[
        [
            "Resource_ID",
            "Cloud_Provider",
            "Service",
            "Cost_USD",
            "Utilization_Percent",
            "Recommendation"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

# Download filtered dataset
st.subheader("Export Data")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Cloud Billing Data",
    data=csv_data,
    file_name="finopsflow_filtered_data.csv",
    mime="text/csv"
)

st.divider()

st.caption(
    "FinOpsFlow | Cloud Cost Intelligence & Unit Economics Engine"
)
st.caption(
    "Prototype using synthetic cloud billing data. "
    "Optimization suggestions are indicative, not guaranteed savings."
)
