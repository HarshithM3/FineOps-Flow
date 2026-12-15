import pandas as pd
from pathlib import Path

# Define dataset paths
base_dir = Path(__file__).resolve().parents[1]
input_file = base_dir / "data" / "cloud_billing.csv"
output_file = base_dir / "data" / "cleaned_cloud_billing.csv"

# Load the original dataset
df = pd.read_csv(input_file)
original_count = len(df)

print("FinOpsFlow - Data Cleaning")
print("=" * 50)

print("Original Records:", original_count)

# Remove duplicate records
df = df.drop_duplicates().copy()

# Remove unnecessary spaces
text_columns = [
    "Cloud_Provider", "Service",
    "Department", "Region", "Resource_ID"
]

for col in text_columns:
    df[col] = df[col].astype("string").str.strip()
    df[col] = df[col].replace("", pd.NA)

# Convert Date column into datetime format
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Convert numerical columns
numeric_columns = [
    "Usage_Hours", "Cost_USD", "Budget_USD",
    "Active_Users", "Utilization_Percent"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove records with missing required values
df = df.dropna(subset=["Date"] + text_columns + numeric_columns)

# Remove invalid negative values
for col in numeric_columns:
    df = df[df[col] >= 0]

# Validate utilization percentage
df = df[df["Utilization_Percent"] <= 100]

# Remove duplicates after standardization
df = df.drop_duplicates()

# Sort records by billing date
df = df.sort_values("Date").reset_index(drop=True)

# Save the cleaned dataset
df.to_csv(output_file, index=False)

# Display cleaning summary
print("Cleaned Records:", len(df))
print("Removed Records:", original_count - len(df))
print("Missing Values:", df.isnull().sum().sum())
print("Duplicate Records:", df.duplicated().sum())

print("\nCleaned Dataset Preview:")
print(df.head())

print("\nCleaned dataset saved successfully!")
print(output_file)
