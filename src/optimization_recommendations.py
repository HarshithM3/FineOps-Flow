import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "cleaned_cloud_billing.csv"

df = pd.read_csv(DATA_PATH)

# Calculate budget variance
df["Budget_Variance"] = df["Cost_USD"] - df["Budget_USD"]

# Generate optimization recommendations
def generate_recommendation(row):
    if row["Utilization_Percent"] < 40:
        return "Review or downsize underutilized resource"
    elif row["Cost_USD"] > row["Budget_USD"]:
        return "Investigate budget overrun and optimize usage"
    elif row["Utilization_Percent"] < 60:
        return "Monitor utilization and consider rightsizing"
    else:
        return "Resource operating efficiently"

df["Recommendation"] = df.apply(generate_recommendation, axis=1)

# Estimate potential savings for underutilized resources
df["Potential_Savings_USD"] = 0.0
underutilized = df["Utilization_Percent"] < 40

df.loc[underutilized, "Potential_Savings_USD"] = (
    df.loc[underutilized, "Cost_USD"] * 0.20
)

# Export recommendations
REPORT_DIR = BASE_DIR / "reports" / "optimization"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

df.to_csv(
    REPORT_DIR / "optimization_recommendations.csv",
    index=False
)

# Display results
print("Cloud Cost Optimization Recommendations")
print("--------------------------------------")
print(df[[
    "Resource_ID",
    "Service",
    "Cost_USD",
    "Utilization_Percent",
    "Recommendation",
    "Potential_Savings_USD"
]])

print("\nTotal Estimated Potential Savings: $",
      round(df["Potential_Savings_USD"].sum(), 2))

print("\nReport saved in:", REPORT_DIR)