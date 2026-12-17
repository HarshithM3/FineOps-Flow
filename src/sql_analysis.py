import pandas as pd
import sqlite3
from pathlib import Path

# Define project paths
base_dir = Path(__file__).resolve().parents[1]
file_path = base_dir / "data" / "cleaned_cloud_billing.csv"

# Load cleaned dataset
df = pd.read_csv(file_path)

# Create database folder
db_dir = base_dir / "database"
db_dir.mkdir(exist_ok=True)

# Connect to SQLite database
conn = sqlite3.connect(db_dir / "finops.db")

# Import dataset into SQL table
df.to_sql("cloud_billing", conn,
          if_exists="replace", index=False)

print("FinOpsFlow - SQL Cost Analysis")
print("=" * 50)

# Query 1: Total cloud expenditure
query1 = """
SELECT
    SUM(Cost_USD) AS Total_Cost,
    SUM(Budget_USD) AS Total_Budget,
    SUM(Cost_USD) - SUM(Budget_USD) AS Budget_Variance
FROM cloud_billing;
"""

# Query 2: Provider-wise expenditure
query2 = """
SELECT Cloud_Provider,
       SUM(Cost_USD) AS Total_Cost
FROM cloud_billing
GROUP BY Cloud_Provider
ORDER BY Total_Cost DESC;
"""

# Query 3: Department-wise expenditure
query3 = """
SELECT Department,
       SUM(Cost_USD) AS Total_Cost,
       ROUND(AVG(Cost_USD), 2) AS Average_Cost
FROM cloud_billing
GROUP BY Department
ORDER BY Total_Cost DESC;
"""

# Query 4: Resources exceeding budget
query4 = """
SELECT Resource_ID, Service,
       Cost_USD, Budget_USD,
       Cost_USD - Budget_USD AS Overspending
FROM cloud_billing
WHERE Cost_USD > Budget_USD
ORDER BY Overspending DESC;
"""

# Query 5: Underutilized resources
query5 = """
SELECT Resource_ID, Cloud_Provider,
       Service, Cost_USD, Utilization_Percent
FROM cloud_billing
WHERE Utilization_Percent < 40
ORDER BY Utilization_Percent ASC;
"""

# Query 6: Top five expensive resources
query6 = """
SELECT Resource_ID, Service, Cost_USD
FROM cloud_billing
ORDER BY Cost_USD DESC
LIMIT 5;
"""

# Query 7: Daily expenditure trends
query7 = """
SELECT Date,
       SUM(Cost_USD) AS Daily_Cost
FROM cloud_billing
GROUP BY Date
ORDER BY Date;
"""

# Query 8: Department budget overruns
query8 = """
SELECT Department,
       SUM(Cost_USD) AS Total_Cost,
       SUM(Budget_USD) AS Total_Budget
FROM cloud_billing
GROUP BY Department
HAVING SUM(Cost_USD) > SUM(Budget_USD);
"""

queries = {
    "overall_summary": query1,
    "provider_cost": query2,
    "department_cost": query3,
    "budget_overruns": query4,
    "underutilized_resources": query5,
    "expensive_resources": query6,
    "daily_cost": query7,
    "department_overruns": query8
}

# Create SQL reports folder
report_dir = base_dir / "reports" / "sql"
report_dir.mkdir(parents=True, exist_ok=True)

# Execute queries and save results
for name, query in queries.items():
    result = pd.read_sql_query(query, conn)

    print("\n" + name.replace("_", " ").title())
    print(result.to_string(index=False))

    result.to_csv(report_dir / f"{name}.csv",
                  index=False)

conn.close()

print("\nSQL Analysis Completed Successfully!")
print("Database and SQL reports generated.")
