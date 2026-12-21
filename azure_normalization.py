import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: Define Project Paths
# ==========================================

project_dir = Path(__file__).resolve().parent.parent

file_path = project_dir / "data/azure/dataset-examples/EA-cost-Actual.csv"

# Alternative location for Azure CSV
if not file_path.exists():
    file_path = project_dir / "data/data/azure/dataset-examples/EA-Cost-Actual.csv"

output_dir = project_dir / "data/processed/azure"
output_file = output_dir / "azure_focus_preview.csv"

try:

    # ==========================================
    # STEP 2: Read Azure Billing Dataset
    # ==========================================

    df = pd.read_csv(file_path, low_memory=False)
    print("\n=== AZURE CHARGE TYPES ===")
    print(df["ChargeType"].value_counts(dropna=False))

    print("\n=== AZURE PRICING MODELS ===")
    print(df["PricingModel"].value_counts(dropna=False))
    print("\n=== COST BY CHARGE TYPE AND PRICING MODEL ===")

    cost_summary = (
    df.groupby(
        ["ChargeType", "PricingModel"],
        dropna=False
    )["CostInBillingCurrency"]
    .agg(["count", "sum"])
)

    print(cost_summary)
    print("\n=== ORIGINAL DATASET ===")
    print("Original Records:", len(df))
    print("Original Columns:", len(df.columns))

    # Remove unwanted spaces from column names
    df.columns = df.columns.str.strip()

    # ==========================================
    # STEP 3: Azure to FOCUS Mapping
    # ==========================================

    column_mapping = {
        "SubscriptionId": "SubAccountId",
        "SubscriptionName": "SubAccountName",
        "CostInBillingCurrency": "BilledCost",
        "BillingCurrencyCode": "BillingCurrency",
        "Date": "ChargePeriodStart",
        "BillingPeriodStartDate": "BillingPeriodStart",
        "BillingPeriodEndDate": "BillingPeriodEnd",
        "ResourceId": "ResourceId",
        "ResourceName": "ResourceName",
        "BillingAccountName": "BillingAccountName",
        "BillingAccountId": "BillingAccountId"
    }

    missing_columns = [
        col for col in column_mapping
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing source columns: {missing_columns}"
        )

    focus_df = df[list(column_mapping)].rename(
        columns=column_mapping
    ).copy()

    print("\n=== FOCUS NORMALIZATION ===")
    print("Normalized Records:", len(focus_df))

    # ==========================================
    # STEP 4: Convert Cost to Numeric
    # ==========================================

    focus_df["BilledCost"] = pd.to_numeric(
        focus_df["BilledCost"],
        errors="coerce"
    )

    # ==========================================
    # STEP 5: Standardize Date Columns
    # ==========================================

    date_columns = [
        "ChargePeriodStart",
        "BillingPeriodStart",
        "BillingPeriodEnd"
    ]

    for col in date_columns:
        focus_df[col] = pd.to_datetime(
            focus_df[col],
            errors="coerce",
            utc=True
        )

    # ==========================================
    # STEP 6: Correct Billing Period End Date
    # ==========================================

    # FOCUS requires an exclusive billing-period
    # end date for this Azure source format.

    focus_df["BillingPeriodEnd"] = (
        focus_df["BillingPeriodEnd"]
        + pd.Timedelta(days=1)
    )

    print("\n=== BILLING PERIOD VALIDATION ===")

    print(
        focus_df[
            ["BillingPeriodStart", "BillingPeriodEnd"]
        ].head()
    )

    invalid_periods = (
        focus_df["BillingPeriodEnd"]
        <= focus_df["BillingPeriodStart"]
    ).sum()

    print("Invalid Billing Periods:", invalid_periods)

    # ==========================================
    # STEP 7: Standardize Currency
    # ==========================================

    focus_df["BillingCurrency"] = (
        focus_df["BillingCurrency"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    # ==========================================
    # STEP 8: Validate Record Counts
    # ==========================================

    print("\n=== RECORD COUNT VALIDATION ===")

    original_count = len(df)
    normalized_count = len(focus_df)

    print("Original Records:", original_count)
    print("Normalized Records:", normalized_count)

    if original_count == normalized_count:
        print("Record Count Validation: PASSED")
    else:
        print("Record Count Validation: FAILED")

    # ==========================================
    # STEP 9: Validate Cost Totals
    # ==========================================

    print("\n=== COST VALIDATION ===")

    original_numeric_cost = pd.to_numeric(
        df["CostInBillingCurrency"],
        errors="coerce"
    )

    source_cost = original_numeric_cost.sum()
    normalized_cost = focus_df["BilledCost"].sum()

    difference = abs(source_cost - normalized_cost)

    print("Source Cost:", source_cost)
    print("Normalized Cost:", normalized_cost)
    print("Cost Difference:", difference)

    invalid_source_costs = original_numeric_cost.isna().sum()
    invalid_normalized_costs = focus_df["BilledCost"].isna().sum()

    print("Invalid Source Costs:", invalid_source_costs)
    print("Invalid Normalized Costs:", invalid_normalized_costs)

    if (
        difference < 0.01
        and invalid_source_costs == 0
        and invalid_normalized_costs == 0
    ):
        print("Cost Preservation Check: PASSED")
    else:
        print("Cost Preservation Check: FAILED")

    # ==========================================
    # STEP 10: Check Missing Values
    # ==========================================

    print("\n=== MISSING VALUES ===")
    print(focus_df.isnull().sum())

    # ==========================================
    # STEP 11: Display FOCUS Columns
    # ==========================================

    print("\n=== FOCUS COLUMNS ===")
    print(focus_df.columns.tolist())

    print("\nTotal FOCUS Preview Columns:")
    print(len(focus_df.columns))

    # ==========================================
    # STEP 12: Display Data Types
    # ==========================================

    print("\n=== DATA TYPES ===")
    print(focus_df.dtypes)

    # ==========================================
    # STEP 13: Validate Important Fields
    # ==========================================

    critical_columns = [
        "SubAccountId",
        "BilledCost",
        "BillingCurrency",
        "ChargePeriodStart",
        "BillingPeriodStart",
        "BillingPeriodEnd"
    ]

    critical_missing = focus_df[
        critical_columns
    ].isnull().sum()

    print("\n=== CRITICAL FIELD VALIDATION ===")
    print(critical_missing)

    if critical_missing.sum() == 0:
        print("Critical Field Completeness: PASSED")
    else:
        print("Critical Field Completeness: FAILED")

    # ==========================================
    # STEP 14: Save Normalized CSV Preview
    # ==========================================

    output_dir.mkdir(parents=True, exist_ok=True)

    focus_df.to_csv(
        output_file,
        index=False
    )

    print("\n=== OUTPUT ===")
    print("FOCUS preview saved successfully!")
    print("Output:", output_file)

    print(
        "\nAzure FOCUS preliminary normalization completed."
    )

except FileNotFoundError:
    print("Error: Azure CSV file not found.")
    print("Checked path:", file_path)

except pd.errors.EmptyDataError:
    print("Error: Azure CSV file is empty.")

except Exception as e:
    print("Error:", e)