import pandas as pd

# Input CSV
csv_file = "data/azure/dataset-examples/EA-Cost-Actual.csv"

# Output Parquet
parquet_file = "data/processed/azure/actual.parquet"

try:
    # Read CSV
    df = pd.read_csv(csv_file, low_memory=False)

    print("Original Records:", len(df))

    # Convert to Parquet
    df.to_parquet(parquet_file, engine="fastparquet", index=False)

    print("\nParquet file created successfully.")

    # Read Parquet again
    parquet_df = pd.read_parquet(parquet_file)

    print("\nRecords in Parquet:")
    print(len(parquet_df))

    print("\nNumber of Columns:")
    print(len(parquet_df.columns))

    print("\nColumn Names:")
    print(parquet_df.columns.tolist())

    print("\nData Types:")
    print(parquet_df.dtypes)

    # Cost verification
    total_cost = parquet_df["CostInBillingCurrency"].sum()

    print("\nTotal Cost:")
    print(total_cost)

except FileNotFoundError:
    print("Error: File not found.")

except Exception as e:
    print("Error:", e)