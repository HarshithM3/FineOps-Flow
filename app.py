
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="FinOpsFlow Dashboard",
    page_icon="☁️",
    layout="wide"
)

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "cleaned_cloud_billing.csv"

st.title("☁️ FinOpsFlow")
st.subheader("Cloud Cost Intelligence Dashboard")

st.markdown(
    "Monitor cloud expenditure, budgets, "
    "resource utilization and unit economics."
)

# Load dataset
@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "Cleaned dataset not found. "
        "Run python src/data_cleaning.py first."
    )
    st.stop()

df["Date"] = pd.to_datetime(df["Date"])

# Sidebar filters
st.sidebar.header("Dashboard Filters")

providers = st.sidebar.multiselect(
    "Cloud Provider",
    options=sorted(df["Cloud_Provider"].unique()),
    default=sorted(df["Cloud_Provider"].unique())
)

departments = st.sidebar.multiselect(
    "Department",
    options=sorted(df["Department"].unique()),
    default=sorted(df["Department"].unique())
)

filtered_df = df[
    df["Cloud_Provider"].isin(providers)
    & df["Department"].isin(departments)
].copy()

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# Calculate summary metrics
total_cost = filtered_df["Cost_USD"].sum()
total_budget = filtered_df["Budget_USD"].sum()
variance = total_cost - total_budget

avg_utilization = filtered_df[
    "Utilization_Percent"
].mean()

cost_per_user = (
    total_cost / filtered_df["Active_Users"].sum()
    if filtered_df["Active_Users"].sum() > 0
    else 0
)

# KPI cards
st.markdown("### Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Cloud Cost", f"${total_cost:,.2f}")
col2.metric("Total Budget", f"${total_budget:,.2f}")
col3.metric(
    "Budget Variance",
    f"${variance:,.2f}",
    delta=f"{variance:,.2f}",
    delta_color="inverse"
)
col4.metric(
    "Average Utilization",
    f"{avg_utilization:.2f}%"
)

st.metric("Cost per Active User", f"${cost_per_user:.2f}")

st.divider()

# Provider analysis
st.subheader("Cloud Provider Expenditure")

provider_data = filtered_df.groupby(
    "Cloud_Provider", as_index=False
)["Cost_USD"].sum()

fig1 = px.pie(
    provider_data,
    names="Cloud_Provider",
    values="Cost_USD",
    hole=0.4,
    title="Cost Distribution by Provider"
)

st.plotly_chart(fig1, use_container_width=True)

# Department expenditure
st.subheader("Department-wise Expenditure")

department_data = filtered_df.groupby(
    "Department", as_index=False
)["Cost_USD"].sum()

fig2 = px.bar(
    department_data,
    x="Department",
    y="Cost_USD",
    color="Department",
    title="Cloud Cost by Department"
)

st.plotly_chart(fig2, use_container_width=True)

# Budget comparison
st.subheader("Actual Cost vs Budget")

budget_data = filtered_df.groupby(
    "Department", as_index=False
)[["Cost_USD", "Budget_USD"]].sum()

fig3 = px.bar(
    budget_data,
    x="Department",
    y=["Cost_USD", "Budget_USD"],
    barmode="group",
    title="Department Budget Comparison"
)

st.plotly_chart(fig3, use_container_width=True)

# Daily spending trend
st.subheader("Daily Cloud Spending")

daily_data = filtered_df.groupby(
    "Date", as_index=False
)["Cost_USD"].sum()

fig4 = px.line(
    daily_data,
    x="Date",
    y="Cost_USD",
    markers=True,
    title="Daily Expenditure Trend"
)

st.plotly_chart(fig4, use_container_width=True)

# Resource optimization
st.subheader("Resource Optimization Opportunities")

underutilized = filtered_df[
    filtered_df["Utilization_Percent"] < 40
].copy()

if not underutilized.empty:
    underutilized["Recommendation"] = (
        "Review resource sizing"
    )

    st.warning(
        f"{len(underutilized)} resources have "
        "utilization below 40%."
    )

    st.dataframe(
        underutilized[
            [
                "Resource_ID",
                "Cloud_Provider",
                "Service",
                "Cost_USD",
                "Utilization_Percent",
                "Recommendation"
            ]
        ],
        use_container_width=True
    )
else:
    st.success("No underutilized resources found.")

# Resource details
st.subheader("Complete Cloud Billing Records")

st.dataframe(
    filtered_df,
    use_container_width=True
)

# Download filtered records
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Data",
    data=csv_data,
    file_name="finops_filtered_data.csv",
    mime="text/csv"
)

st.caption("FinOpsFlow | Cloud Cost Intelligence Prototype")
