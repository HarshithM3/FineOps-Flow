import pandas as pd
from pathlib import Path

# Load cleaned cloud billing dataset
base_dir = Path(__file__).resolve().parents[1]
file_path = base_dir / "data" / "cleaned_cloud_billing.csv"

df = pd.read_csv(file_path)

print("FinOpsFlow - Cloud Cost Analysis")
print("=" * 50)

# Overall cloud expenditure
total_cost = df["Cost_USD"].sum()
total_budget = df["Budget_USD"].sum()

print("\nOverall Cost Summary")
print("Total Cloud Cost: $", total_cost)
print("Total Budget: $", total_budget)
print("Budget Variance: $", total_cost - total_budget)

# Cloud provider-wise expenditure
provider_cost = df.groupby("Cloud_Provider")["Cost_USD"].sum()

print("\nCloud Provider-wise Cost:")
print(provider_cost.sort_values(ascending=False))

# Department-wise expenditure
department_cost = df.groupby("Department")["Cost_USD"].sum()

print("\nDepartment-wise Cost:")
print(department_cost.sort_values(ascending=False))

# Service-wise expenditure
service_cost = df.groupby("Service")["Cost_USD"].sum()

print("\nService-wise Cost:")
print(service_cost.sort_values(ascending=False))

# Region-wise expenditure
region_cost = df.groupby("Region")["Cost_USD"].sum()

print("\nRegion-wise Cost:")
print(region_cost.sort_values(ascending=False))

# Calculate budget variance
df["Budget_Variance"] = df["Cost_USD"] - df["Budget_USD"]

# Identify resources exceeding budget
over_budget = df[df["Budget_Variance"] > 0]

print("\nResources Exceeding Budget:")
print(over_budget[
    ["Resource_ID", "Service", "Cost_USD",
     "Budget_USD", "Budget_Variance"]
])

# Identify top five expensive resources
print("\nTop 5 Expensive Resources:")
print(df.nlargest(5, "Cost_USD")[
    ["Resource_ID", "Cloud_Provider",
     "Service", "Cost_USD"]
])

# Identify underutilized resources
underutilized = df[df["Utilization_Percent"] < 40]

print("\nUnderutilized Resources:")
print(underutilized[
    ["Resource_ID", "Service",
     "Cost_USD", "Utilization_Percent"]
])

print("\nTotal Underutilized Resources:",
      len(underutilized))

# Budget utilization percentage
if total_budget > 0:
    budget_utilization = (total_cost / total_budget) * 100
    print("\nBudget Utilization:",
          round(budget_utilization, 2), "%")

# Save analysis reports
report_dir = base_dir / "reports"
report_dir.mkdir(exist_ok=True)

provider_cost.to_csv(report_dir / "provider_cost.csv")
department_cost.to_csv(report_dir / "department_cost.csv")
service_cost.to_csv(report_dir / "service_cost.csv")
over_budget.to_csv(report_dir / "budget_overruns.csv", index=False)
underutilized.to_csv(report_dir / "underutilized_resources.csv", index=False)

print("\nCost Analysis Completed Successfully!")
print("Analysis reports saved in reports folder.")
