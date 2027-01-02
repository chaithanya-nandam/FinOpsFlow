
    
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = ROOT / "data" / "processed" / "aws" / "aws_cur_focus.parquet"
OUTPUT_DIR = ROOT / "reports" / "aws_optimization"

REQUIRED_COLUMNS = [
    "ServiceName",
    "ResourceId",
    "BilledCost",
    "EffectiveCost",
    "ChargeDescription",
    "x_AWSLineItemType",
]


def load_data():
    print("Loading AWS FOCUS dataset...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {INPUT_FILE}")

    df = pd.read_parquet(INPUT_FILE)

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    for col in ["BilledCost", "EffectiveCost"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df


def generate_recommendations(df):
    recommendations = []

    # Rule 1: High-cost services
    service_costs = (
        df.groupby("ServiceName", dropna=False)
        .agg(
            BilledCost=("BilledCost", "sum"),
            EffectiveCost=("EffectiveCost", "sum"),
        )
        .reset_index()
    )

    for _, row in service_costs.iterrows():
        if row["BilledCost"] >= 10:
            recommendations.append({
                "Category": "High-Cost Service",
                "ServiceName": row["ServiceName"],
                "ResourceId": "N/A",
                "BilledCost": round(row["BilledCost"], 6),
                "EffectiveCost": round(row["EffectiveCost"], 6),
                "Recommendation": (
                    "Review service usage, billing details, and "
                    "available cost optimization options."
                ),
                "Priority": "High",
            })

    # Rule 2: High-cost resources
    resource_df = df[
        df["ResourceId"].notna()
        & (df["ResourceId"].astype(str).str.strip() != "")
    ]

    resource_costs = (
        resource_df.groupby(["ServiceName", "ResourceId"], dropna=False)
        .agg(
            BilledCost=("BilledCost", "sum"),
            EffectiveCost=("EffectiveCost", "sum"),
        )
        .reset_index()
    )

    for _, row in resource_costs.iterrows():
        if row["EffectiveCost"] >= 20:
            recommendations.append({
                "Category": "High-Cost Resource",
                "ServiceName": row["ServiceName"],
                "ResourceId": row["ResourceId"],
                "BilledCost": round(row["BilledCost"], 6),
                "EffectiveCost": round(row["EffectiveCost"], 6),
                "Recommendation": (
                    "Review resource configuration, instance type, "
                    "workload demand, and utilization before "
                    "considering any changes."
                ),
                "Priority": "High",
            })

    # Rule 3: On-Demand usage
    ondemand = df[
        df["ChargeDescription"].astype(str).str.contains(
            "On-Demand", case=False, na=False
        )
    ]

    if not ondemand.empty:
        recommendations.append({
            "Category": "On-Demand Usage",
            "ServiceName": "Amazon EC2",
            "ResourceId": "Multiple",
            "BilledCost": round(ondemand["BilledCost"].sum(), 6),
            "EffectiveCost": round(ondemand["EffectiveCost"].sum(), 6),
            "Recommendation": (
                "Evaluate Savings Plans or Reserved Instances "
                "for stable, predictable workloads."
            ),
            "Priority": "Medium",
        })

    # Rule 4: Spot usage
    spot = df[
        df["ChargeDescription"].astype(str).str.contains(
            "Spot", case=False, na=False
        )
    ]

    if not spot.empty:
        recommendations.append({
            "Category": "Spot Usage",
            "ServiceName": "Amazon EC2",
            "ResourceId": "Multiple",
            "BilledCost": round(spot["BilledCost"].sum(), 6),
            "EffectiveCost": round(spot["EffectiveCost"].sum(), 6),
            "Recommendation": (
                "Review whether Spot workloads are suitable "
                "for interruption-tolerant applications."
            ),
            "Priority": "Medium",
        })

    # Rule 5: Reserved Instance commitment allocations
    commitment = df[
        (df["x_AWSLineItemType"].astype(str) == "DiscountedUsage")
        & (df["EffectiveCost"] > 0)
    ]

    if not commitment.empty:
        recommendations.append({
            "Category": "Commitment Allocation",
            "ServiceName": "Multiple",
            "ResourceId": "Multiple",
            "BilledCost": round(commitment["BilledCost"].sum(), 6),
            "EffectiveCost": round(
                commitment["EffectiveCost"].sum(), 6
            ),
            "Recommendation": (
                "Review Reserved Instance usage and allocation. "
                "Check commitment utilization and suitability."
            ),
            "Priority": "Medium",
        })

    result = pd.DataFrame(recommendations)

    if not result.empty:
        result = result.sort_values(
            by=["Priority", "EffectiveCost"],
            ascending=[True, False],
        )

    return result


def save_reports(df, recommendations):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    csv_file = OUTPUT_DIR / "aws_optimization_recommendations.csv"
    report_file = (
        OUTPUT_DIR / "aws_cost_optimization_recommendations_day2.md"
    )

    recommendations.to_csv(csv_file, index=False)

    total_billed = df["BilledCost"].sum()
    total_effective = df["EffectiveCost"].sum()

    report = f"""# AWS Cost Optimization Recommendations - Week 4 Day 2

## Dataset Summary

- Total records: {len(df)}
- Total Billed Cost: {total_billed:.6f} USD
- Total Effective Cost: {total_effective:.6f} USD
- Recommendations generated: {len(recommendations)}

## Rule-Based Recommendations

"""

    if recommendations.empty:
        report += "No recommendations matched the configured rules.\n"
    else:
        report += recommendations.to_markdown(index=False)

    report += """

## Limitations

- Recommendations are generated using predefined cost rules.
- High cost does not automatically mean waste.
- Utilization and workload requirements are not available.
- No resources are automatically modified or stopped.
- Savings amounts are not estimated without sufficient evidence.
- The input is a historical public AWS CUR sample, not a live account.

## Result

Rule-based AWS cost optimization recommendations generated successfully.
"""

    report_file.write_text(report, encoding="utf-8")

    print("\nRecommendations generated:", len(recommendations))
    print("Total Billed Cost:", round(total_billed, 6))
    print("Total Effective Cost:", round(total_effective, 6))
    print("\nReports saved to:", OUTPUT_DIR)


def main():
    print("Starting AWS cost optimization recommendations...")

    df = load_data()
    recommendations = generate_recommendations(df)
    save_reports(df, recommendations)

    print("\nAWS cost optimization recommendations completed.")


if __name__ == "__main__":
    main()
