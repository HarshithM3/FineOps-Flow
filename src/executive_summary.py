import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "cleaned_cloud_billing.csv"

df = pd.read_csv(DATA_PATH)

# Calculate key metrics
total_cost = df["Cost_USD"].sum()
total_budget = df["Budget_USD"].sum()
budget_variance = total_budget - total_cost
average_utilization = df["Utilization_Percent"].mean()

# Identify underutilized resources
underutilized = df[df["Utilization_Percent"] < 40]

# Identify budget overruns
overruns = df[df["Cost_USD"] > df["Budget_USD"]]

# Estimate potential savings
potential_savings = underutilized["Cost_USD"].sum() * 0.20

# Create executive summary
summary = pd.DataFrame({
    "Metric": [
        "Total Cloud Cost (USD)",
        "Total Budget (USD)",
        "Remaining Budget (USD)",
        "Average Resource Utilization (%)",
        "Underutilized Resources",
        "Resources Over Budget",
        "Estimated Potential Savings (USD)"
    ],
    "Value": [
        round(total_cost, 2),
        round(total_budget, 2),
        round(budget_variance, 2),
        round(average_utilization, 2),
        len(underutilized),
        len(overruns),
        round(potential_savings, 2)
    ]
})

# Save report
REPORT_DIR = BASE_DIR / "reports" / "executive_summary"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

summary.to_csv(REPORT_DIR / "executive_summary.csv", index=False)

print("EXECUTIVE SUMMARY")
print(summary.to_string(index=False))
print("\nReport saved:", REPORT_DIR)