import pandas as pd

file_path = "data/azure/dataset-examples/EA-Cost-Actual.csv"

df = pd.read_csv(file_path, low_memory=False)

print("Record Count:", len(df))
print("Column Count:", len(df.columns))
print("\nTotal Cost:")
print(df["CostInBillingCurrency"].sum())

print("\nMissing Values:")
print(df.isnull().sum().sum())
print(df.isnull().sum().sort_values(ascending=False).head(15))