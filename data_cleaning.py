import pandas as pd

file_path = "data/azure/dataset-examples/EA-Cost-Actual.csv"

try:
    # Load dataset
    df = pd.read_csv(file_path, low_memory=False)

    print("Original Rows:", len(df))

    # Remove unwanted spaces from column names
    df.columns = df.columns.str.strip()

    # Remove unwanted spaces from text columns
    text_columns = df.select_dtypes(include="object").columns

    for col in text_columns:
        df[col] = df[col].astype(str).str.strip()

    # Correct cost column
    cost_column = "CostInBillingCurrency"

    # Convert to numeric
    df[cost_column] = pd.to_numeric(
        df[cost_column],
        errors="coerce"
    )

    print("\nMissing values in cost column:")
    print(df[cost_column].isnull().sum())

    print("\nRows with invalid cost values:")
    print(df[df[cost_column].isnull()].shape[0])

    print("\nDataset Shape:")
    print(df.shape)

    print("\nFirst 5 Records:")
    print(df.head())

except FileNotFoundError:
    print("Error: File not found.")

except pd.errors.EmptyDataError:
    print("Error: CSV file is empty.")

except Exception as e:
    print("Unexpected Error:", e)