import pandas as pd

# Path to Azure billing dataset
file_path = "data/azure/dataset-examples/EA-Cost-Actual.csv"

try:
    # Read CSV
    df = pd.read_csv(file_path, low_memory=False)

    # Check if file is empty
    if df.empty:
        print("Error: CSV file is empty.")

    else:
        print("\n=== First 5 Records ===")
        print(df.head())

        print("\n=== Total Records ===")
        print(len(df))

        print("\n=== Number of Columns ===")
        print(len(df.columns))

        print("\n=== Column Names ===")
        print(df.columns.tolist())

        print("\n=== Data Types ===")
        print(df.dtypes)

except FileNotFoundError:
    print("Error: File not found.")

except pd.errors.EmptyDataError:
    print("Error: CSV file contains no data.")

except Exception as e:
    print(f"Unexpected error: {e}")
