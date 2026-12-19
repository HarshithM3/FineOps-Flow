import pandas as pd
from pathlib import Path

# Define project paths
base_dir = Path(__file__).resolve().parents[1]
file_path = base_dir / "data" / "cleaned_cloud_billing.csv"

# Load cleaned dataset
df = pd.read_csv(file_path)

print("FinOpsFlow - Unit Economics Engine")
print("=" * 50)

# Calculate cost per active user
df["Cost_Per_User"] = (
    df["Cost_USD"] /
    df["Active_Users"].replace(0, float("nan"))
).round(2)

# Calculate cost per usage hour
df["Cost_Per_Hour"] = (
    df["Cost_USD"] /
    df["Usage_Hours"].replace(0, float("nan"))
).round(2)

# Calculate budget variance
df["Budget_Variance"] = (
    df["Cost_USD"] - df["Budget_USD"]
)

# Calculate budget utilization percentage
df["Budget_Utilization"] = (
    df["Cost_USD"] /
    df["Budget_USD"].replace(0, float("nan")) * 100
).round(2)

# Identify resource efficiency
def efficiency(utilization):
    if utilization < 40:
        return "Low"
    elif utilization < 75:
        return "Moderate"
    else:
        return "High"

df["Efficiency_Level"] = df[
    "Utilization_Percent"
].apply(efficiency)

# Generate optimization recommendations
def recommend(row):
    if row["Utilization_Percent"] < 40:
        return "Review resource sizing"
    elif row["Cost_USD"] > row["Budget_USD"]:
        return "Investigate budget overrun"
    elif row["Utilization_Percent"] >= 90:
        return "Monitor resource capacity"
    else:
        return "Continue monitoring"

df["Recommendation"] = df.apply(recommend, axis=1)

# Calculate provider-wise unit economics
provider_summary = df.groupby("Cloud_Provider").agg(
    Total_Cost=("Cost_USD", "sum"),
    Total_User_Count=("Active_Users", "sum"),
    Total_Hours=("Usage_Hours", "sum"),
    Total_Budget=("Budget_USD", "sum")
).reset_index()

provider_summary["Cost_Per_User"] = (
    provider_summary["Total_Cost"] /
    provider_summary["Total_User_Count"].replace(
        0, float("nan")
    )
).round(2)

provider_summary["Cost_Per_Hour"] = (
    provider_summary["Total_Cost"] /
    provider_summary["Total_Hours"].replace(
        0, float("nan")
    )
).round(2)

# Identify potentially underutilized resources
optimization = df[
    df["Utilization_Percent"] < 40
].copy()

# Illustrative savings scenario
optimization["Estimated_Savings"] = (
    optimization["Cost_USD"] * 0.20
).round(2)

# Display results
print("\nResource Unit Economics:")
print(df[
    ["Resource_ID", "Cost_Per_User",
     "Cost_Per_Hour", "Efficiency_Level"]
].to_string(index=False))

print("\nProvider-wise Unit Economics:")
print(provider_summary.to_string(index=False))

print("\nOptimization Opportunities:")
print(optimization[
    ["Resource_ID", "Cost_USD",
     "Utilization_Percent", "Estimated_Savings"]
].to_string(index=False))

print("\nEstimated Savings Scenario: $",
      round(optimization["Estimated_Savings"].sum(), 2))

# Save generated reports
report_dir = base_dir / "reports" / "unit_economics"
report_dir.mkdir(parents=True, exist_ok=True)

df.to_csv(
    report_dir / "resource_unit_economics.csv",
    index=False
)

provider_summary.to_csv(
    report_dir / "provider_unit_economics.csv",
    index=False
)

optimization.to_csv(
    report_dir / "optimization_opportunities.csv",
    index=False
)

print("\nUnit Economics Engine Completed Successfully!")
print("All three reports generated.")
