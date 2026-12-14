import pandas as pd
from pathlib import Path

# Load cloud billing dataset
file_path = Path(__file__).resolve().parents[1] / "data" / "cloud_billing.csv"
df = pd.read_csv(file_path)

print("FinOpsFlow - Cloud Billing Data Exploration")
print("=" * 50)

# Display first five records
print("\nFirst 5 Records:")
print(df.head())

# Display dataset dimensions
print("\nDataset Dimensions:")
print("Total Records:", df.shape[0])
print("Total Columns:", df.shape[1])

# Display column names
print("\nColumn Names:")
print(df.columns.tolist())

# Display data types
print("\nData Types:")
print(df.dtypes)

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# Display statistical summary
print("\nStatistical Summary:")
print(df.describe())

# Identify cloud providers
print("\nCloud Providers:")
print(df["Cloud_Provider"].unique())

# Identify departments
print("\nDepartments:")
print(df["Department"].unique())

# Calculate basic cost metrics
print("\nCloud Cost Summary:")
print("Total Cloud Cost: $", df["Cost_USD"].sum())
print("Average Resource Cost: $", round(df["Cost_USD"].mean(), 2))
print("Maximum Resource Cost: $", df["Cost_USD"].max())
print("Minimum Resource Cost: $", df["Cost_USD"].min())

print("\nData Exploration Completed Successfully.")
