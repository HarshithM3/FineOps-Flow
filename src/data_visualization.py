import pandas as pd
import plotly.express as px
from pathlib import Path

# Define project paths
base_dir = Path(__file__).resolve().parents[1]
file_path = base_dir / "data" / "cleaned_cloud_billing.csv"

# Load cleaned dataset
df = pd.read_csv(file_path)
df["Date"] = pd.to_datetime(df["Date"])

# Create visualization folder
output_dir = base_dir / "visualizations"
output_dir.mkdir(exist_ok=True)

print("FinOpsFlow - Data Visualization")
print("=" * 50)

# Chart 1: Cloud provider expenditure
provider_cost = df.groupby(
    "Cloud_Provider", as_index=False
)["Cost_USD"].sum()

fig1 = px.pie(
    provider_cost,
    names="Cloud_Provider",
    values="Cost_USD",
    title="Cloud Expenditure by Provider",
    hole=0.45
)

fig1.write_html(output_dir / "provider_cost.html")

# Chart 2: Department expenditure
department_cost = df.groupby(
    "Department", as_index=False
)["Cost_USD"].sum()

fig2 = px.bar(
    department_cost,
    x="Department",
    y="Cost_USD",
    color="Department",
    title="Department-wise Cloud Expenditure",
    text_auto=True
)

fig2.write_html(output_dir / "department_cost.html")

# Chart 3: Daily expenditure trends
daily_cost = df.groupby(
    "Date", as_index=False
)["Cost_USD"].sum()

fig3 = px.line(
    daily_cost,
    x="Date",
    y="Cost_USD",
    markers=True,
    title="Daily Cloud Spending Trends"
)

fig3.write_html(output_dir / "daily_cost.html")

# Chart 4: Actual cost vs allocated budget
budget_data = df.groupby(
    "Department", as_index=False
)[["Cost_USD", "Budget_USD"]].sum()

fig4 = px.bar(
    budget_data,
    x="Department",
    y=["Cost_USD", "Budget_USD"],
    barmode="group",
    title="Actual Expenditure vs Allocated Budget"
)

fig4.write_html(output_dir / "budget_comparison.html")

# Chart 5: Resource utilization
fig5 = px.scatter(
    df,
    x="Utilization_Percent",
    y="Cost_USD",
    color="Cloud_Provider",
    hover_name="Resource_ID",
    hover_data=["Service", "Department"],
    title="Resource Utilization vs Cloud Cost"
)

fig5.add_vline(
    x=40,
    line_dash="dash",
    line_color="red",
    annotation_text="Low utilization threshold"
)

fig5.write_html(output_dir / "resource_utilization.html")

# Chart 6: Top 10 expensive resources
top_resources = df.nlargest(10, "Cost_USD")

fig6 = px.bar(
    top_resources,
    x="Cost_USD",
    y="Resource_ID",
    color="Cloud_Provider",
    orientation="h",
    hover_data=["Service", "Department"],
    title="Top 10 Expensive Cloud Resources"
)

fig6.update_yaxes(categoryorder="total ascending")

fig6.write_html(output_dir / "expensive_resources.html")

print("\n6 interactive charts generated successfully!")

for file in sorted(output_dir.glob("*.html")):
    print("Generated:", file.name)

print("\nVisualization completed successfully!")
