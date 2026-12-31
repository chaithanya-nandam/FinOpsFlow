
from pathlib import Path

import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "aws"
    / "aws_cur_focus.parquet"
)

OUTPUT_DIR = PROJECT_ROOT / "reports" / "aws_analytics"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_dataset():
    """Load and validate the AWS FOCUS dataset."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"AWS FOCUS dataset not found: {INPUT_FILE}"
        )

    df = pd.read_parquet(INPUT_FILE)

    required_columns = [
        "ServiceName",
        "RegionId",
        "ChargePeriodStart",
        "BilledCost",
        "EffectiveCost",
        "BillingCurrency",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["ChargePeriodStart"] = pd.to_datetime(
        df["ChargePeriodStart"],
        utc=True,
        errors="coerce",
    )

    for column in ["BilledCost", "EffectiveCost"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    if df[required_columns].isna().any().any():
        raise ValueError(
            "Required analysis columns contain missing or invalid values."
        )

    if df["BillingCurrency"].nunique() != 1:
        raise ValueError(
            "Multiple billing currencies found. "
            "Separate currency analysis is required."
        )

    return df


def create_service_analysis(df):
    """Calculate AWS costs grouped by service."""

    result = (
        df.groupby("ServiceName", as_index=False)
        .agg(
            RecordCount=("ServiceName", "size"),
            BilledCost=("BilledCost", "sum"),
            EffectiveCost=("EffectiveCost", "sum"),
        )
        .sort_values("BilledCost", ascending=False)
    )

    result["BilledCost"] = result["BilledCost"].round(6)
    result["EffectiveCost"] = result["EffectiveCost"].round(6)

    result.to_csv(
        OUTPUT_DIR / "aws_service_cost_analysis.csv",
        index=False,
    )

    return result


def create_region_analysis(df):
    """Calculate AWS costs grouped by region."""

    result = (
        df.groupby("RegionId", as_index=False)
        .agg(
            RecordCount=("RegionId", "size"),
            BilledCost=("BilledCost", "sum"),
            EffectiveCost=("EffectiveCost", "sum"),
        )
        .sort_values("BilledCost", ascending=False)
    )

    result["BilledCost"] = result["BilledCost"].round(6)
    result["EffectiveCost"] = result["EffectiveCost"].round(6)

    result.to_csv(
        OUTPUT_DIR / "aws_region_cost_analysis.csv",
        index=False,
    )

    return result


def create_daily_analysis(df):
    """Calculate AWS costs grouped by calendar day in UTC."""

    df = df.copy()

    df["ChargeDate"] = (
        df["ChargePeriodStart"]
        .dt.strftime("%Y-%m-%d")
    )

    result = (
        df.groupby("ChargeDate", as_index=False)
        .agg(
            RecordCount=("ChargeDate", "size"),
            BilledCost=("BilledCost", "sum"),
            EffectiveCost=("EffectiveCost", "sum"),
        )
        .sort_values("ChargeDate")
    )

    result["BilledCost"] = result["BilledCost"].round(6)
    result["EffectiveCost"] = result["EffectiveCost"].round(6)

    result.to_csv(
        OUTPUT_DIR / "aws_daily_cost_analysis.csv",
        index=False,
    )

    return result


def main():
    print("Loading AWS FOCUS dataset...")

    df = load_dataset()

    print(f"Total records: {len(df)}")
    print(f"Currency: {df['BillingCurrency'].iloc[0]}")

    service_result = create_service_analysis(df)
    region_result = create_region_analysis(df)
    daily_result = create_daily_analysis(df)

    print("\nSERVICE-WISE COST ANALYSIS")
    print(service_result.head(10).to_string(index=False))

    print("\nREGION-WISE COST ANALYSIS")
    print(region_result.head(10).to_string(index=False))

    print("\nDAILY COST ANALYSIS")
    print(daily_result.to_string(index=False))

    print("\nCOST TOTAL RECONCILIATION")

    print(
        "Dataset BilledCost:",
        round(df["BilledCost"].sum(), 6),
    )

    print(
        "Service BilledCost:",
        round(service_result["BilledCost"].sum(), 6),
    )

    print(
        "Region BilledCost:",
        round(region_result["BilledCost"].sum(), 6),
    )

    print(
        "Daily BilledCost:",
        round(daily_result["BilledCost"].sum(), 6),
    )

    print("\nGenerated CSV reports:")
    print(OUTPUT_DIR)


if __name__ == "__main__":
    main()
