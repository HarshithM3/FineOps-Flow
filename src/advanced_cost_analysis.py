import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "cleaned_cloud_billing.csv"

df = pd.read_csv(DATA_PATH)

# 1. Service-wise cloud cost
service_cost = df.groupby("Service")["Cost_USD"].sum().reset_index()
service_cost = service_cost.sort_values(
    by="Cost_USD", ascending=False
)

# 2. Top 5 expensive resources
top_resources = df.nlargest(5, "Cost_USD")

# 3. Budget overruns
df["Budget_Variance"] = df["Cost_USD"] - df["Budget_USD"]

budget_overruns = df[df["Budget_Variance"] > 0]

# 4. Underutilized resources
underutilized = df[df["Utilization_Percent"] < 40]

# 5. Export reports
REPORT_DIR = BASE_DIR / "reports" / "advanced_analysis"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

service_cost.to_csv(REPORT_DIR / "service_cost.csv", index=False)
top_resources.to_csv(REPORT_DIR / "top_5_resources.csv", index=False)
budget_overruns.to_csv(REPORT_DIR / "budget_overruns.csv", index=False)
underutilized.to_csv(REPORT_DIR / "underutilized_resources.csv", index=False)

print("Advanced Cost Analysis Completed!")
print("\nService-wise Cost:")
print(service_cost)
print("\nTop 5 Expensive Resources:")
print(top_resources[["Resource_ID", "Service", "Cost_USD"]])
print("\nBudget Overruns:")
print(budget_overruns[["Resource_ID", "Budget_Variance"]])
print("\nUnderutilized Resources:")
print(underutilized[["Resource_ID", "Utilization_Percent"]])

print("\nReports saved in:", REPORT_DIR)