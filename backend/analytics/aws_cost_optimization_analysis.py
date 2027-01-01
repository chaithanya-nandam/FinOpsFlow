
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = ROOT / "data/processed/aws/aws_cur_focus.parquet"
OUTPUT_DIR = ROOT / "reports/aws_optimization"

def main():
    print("Starting AWS cost optimization analysis...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

    df = pd.read_parquet(INPUT_FILE)

    required_columns = [
        "ServiceName",
        "ResourceId",
        "BilledCost",
        "EffectiveCost",
        "BillingCurrency",
        "ChargePeriodStart",
        "x_AWSLineItemType",
    ]

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["BilledCost"] = pd.to_numeric(df["BilledCost"], errors="coerce").fillna(0)
    df["EffectiveCost"] = pd.to_numeric(df["EffectiveCost"], errors="coerce").fillna(0)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Service-wise spending analysis
    service_costs = (
        df.groupby("ServiceName", dropna=False)
        .agg(
            BilledCost=("BilledCost", "sum"),
            EffectiveCost=("EffectiveCost", "sum"),
            RecordCount=("ServiceName", "size"),
        )
        .reset_index()
        .sort_values("EffectiveCost", ascending=False)
    )

    service_costs.to_csv(
        OUTPUT_DIR / "aws_high_cost_services.csv", index=False
    )

    # Resource-wise spending analysis
    resource_df = df[df["ResourceId"].notna() & (df["ResourceId"].astype(str).str.strip() != "")]

    resource_costs = (
        resource_df.groupby(["ServiceName", "ResourceId"], dropna=False)
        .agg(
            BilledCost=("BilledCost", "sum"),
            EffectiveCost=("EffectiveCost", "sum"),
            RecordCount=("ResourceId", "size"),
        )
        .reset_index()
        .sort_values("EffectiveCost", ascending=False)
    )

    resource_costs.to_csv(
        OUTPUT_DIR / "aws_high_cost_resources.csv", index=False
    )

    total_billed = df["BilledCost"].sum()
    total_effective = df["EffectiveCost"].sum()

    service_total = service_costs["BilledCost"].sum()
    resource_billed = resource_costs["BilledCost"].sum()
    resource_effective = resource_costs["EffectiveCost"].sum()

    top_services = service_costs.head(10)
    top_resources = resource_costs.head(10)

    top_service_name = (
        str(top_services.iloc[0]["ServiceName"])
        if not top_services.empty else "N/A"
    )

    top_service_cost = (
        float(top_services.iloc[0]["BilledCost"])
        if not top_services.empty else 0
    )

    report = f"""# AWS Cost Optimization Analysis - Week 4 Day 1

## Dataset Summary
- Input file: aws_cur_focus.parquet
- Total records: {len(df)}
- Billing currencies: {', '.join(map(str, df['BillingCurrency'].dropna().unique()))}
- Total Billed Cost: {total_billed:.6f}
- Total Effective Cost: {total_effective:.6f}

## High-Cost Services

{top_services.to_markdown(index=False)}

## Top 10 Resources by Effective Cost

{top_resources.to_markdown(index=False)}

## Resource Cost Coverage
- Billed cost across identified resources: {resource_billed:.6f}
- Effective cost across identified resources: {resource_effective:.6f}
- Resource costs do not represent the full dataset total because some charges have no ResourceId.

## Initial Optimization Investigation Areas
1. Review high-cost EC2 instances and their instance types.
2. Investigate whether On-Demand workloads are suitable for Savings Plans or Reserved Instances.
3. Review Spot usage and workload suitability.
4. Examine resources with high EffectiveCost even when BilledCost is zero, as these may include commitment allocations.
5. Investigate service-level costs and resource usage before proposing changes.

## Limitations
- This is a historical public AWS CUR sample, not a live AWS account.
- The dataset does not establish current resource status or utilization.
- Cost analysis alone cannot confirm that a resource is idle or safe to stop.
- Recommendations require workload, usage, and operational validation.

## Result
AWS service-wise and resource-wise cost analysis completed successfully.
"""

    (OUTPUT_DIR / "aws_cost_optimization_analysis_day1.md").write_text(
        report, encoding="utf-8"
    )

    print("AWS cost optimization analysis completed.")
    print(f"Total records: {len(df)}")
    print(f"Total Billed Cost: {total_billed:.6f}")
    print(f"Total Effective Cost: {total_effective:.6f}")
    print(f"Highest-cost service by EffectiveCost: {top_service_name}")
    print(f"Top service BilledCost: {top_service_cost:.6f}")
    print(f"Reports saved to: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
