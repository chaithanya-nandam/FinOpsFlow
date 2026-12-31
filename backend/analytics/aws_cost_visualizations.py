
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "reports" / "aws_analytics"
OUTPUT_DIR = INPUT_DIR / "visualizations"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_analysis_files():
    """Load the three CSV analysis outputs."""

    service_file = INPUT_DIR / "aws_service_cost_analysis.csv"
    region_file = INPUT_DIR / "aws_region_cost_analysis.csv"
    daily_file = INPUT_DIR / "aws_daily_cost_analysis.csv"

    for file in [service_file, region_file, daily_file]:
        if not file.exists():
            raise FileNotFoundError(f"Required file not found: {file}")

    services = pd.read_csv(service_file)
    regions = pd.read_csv(region_file)
    daily = pd.read_csv(daily_file)

    return services, regions, daily


def create_service_chart(services):
    """Create a chart showing the top 10 AWS services by BilledCost."""

    top_services = services.nlargest(10, "BilledCost")
    chart_data = top_services.sort_values("BilledCost")

    plt.figure(figsize=(12, 7))
    plt.barh(chart_data["ServiceName"], chart_data["BilledCost"])

    plt.title("Top 10 AWS Services by BilledCost")
    plt.xlabel("BilledCost (USD)")
    plt.ylabel("AWS Service")
    plt.tight_layout()

    output_file = OUTPUT_DIR / "aws_top_services.png"
    plt.savefig(output_file, dpi=150)
    plt.close()

    print(f"Created: {output_file}")


def create_region_chart(regions):
    """Create a chart showing the top 10 region categories by BilledCost."""

    top_regions = regions.nlargest(10, "BilledCost")
    chart_data = top_regions.sort_values("BilledCost")

    plt.figure(figsize=(10, 7))
    plt.barh(chart_data["RegionId"], chart_data["BilledCost"])

    plt.title("Top 10 AWS Region Categories by BilledCost")
    plt.xlabel("BilledCost (USD)")
    plt.ylabel("Region")
    plt.tight_layout()

    output_file = OUTPUT_DIR / "aws_region_costs.png"
    plt.savefig(output_file, dpi=150)
    plt.close()

    print(f"Created: {output_file}")


def create_daily_chart(daily):
    """Create a line chart showing daily BilledCost."""

    daily = daily.sort_values("ChargeDate")

    plt.figure(figsize=(13, 6))
    plt.plot(
        daily["ChargeDate"],
        daily["BilledCost"],
        marker="o",
    )

    plt.title("Daily AWS BilledCost Trend - December 2018")
    plt.xlabel("Date")
    plt.ylabel("BilledCost (USD)")
    plt.xticks(rotation=60)
    plt.grid(True)
    plt.tight_layout()

    output_file = OUTPUT_DIR / "aws_daily_cost_trend.png"
    plt.savefig(output_file, dpi=150)
    plt.close()

    print(f"Created: {output_file}")


def create_cost_insights(services, regions, daily):
    """Generate a Markdown report containing cost insights."""

    top_service = services.nlargest(1, "BilledCost").iloc[0]
    top_region = regions.nlargest(1, "BilledCost").iloc[0]
    highest_day = daily.nlargest(1, "BilledCost").iloc[0]
    lowest_day = daily.nsmallest(1, "BilledCost").iloc[0]

    total_billed_cost = services["BilledCost"].sum()
    total_effective_cost = services["EffectiveCost"].sum()

    service_share = (
        top_service["BilledCost"] / total_billed_cost * 100
        if total_billed_cost else 0
    )

    region_share = (
        top_region["BilledCost"] / total_billed_cost * 100
        if total_billed_cost else 0
    )

    report = f"""# Week 3 Day 4 - AWS Cost Insights

## 1. Overview

- Total AWS services analyzed: {len(services)}
- Region categories analyzed: {len(regions)}
- Days analyzed: {len(daily)}
- Currency: USD

## 2. Service Cost Insights

- Highest-cost service: {top_service['ServiceName']}
- BilledCost: ${top_service['BilledCost']:.6f}
- Share of total BilledCost: {service_share:.2f}%

The service-wise chart highlights the top 10 services by BilledCost.

## 3. Region Cost Insights

- Highest-cost region/category: {top_region['RegionId']}
- BilledCost: ${top_region['BilledCost']:.6f}
- Share of total BilledCost: {region_share:.2f}%

Note: The global category is not a geographic AWS region.

## 4. Daily Cost Insights

- Highest-cost day: {highest_day['ChargeDate']}
- Highest daily BilledCost: ${highest_day['BilledCost']:.6f}
- Lowest-cost day: {lowest_day['ChargeDate']}
- Lowest daily BilledCost: ${lowest_day['BilledCost']:.6f}

The daily trend chart shows the variation in BilledCost during December 2018.

## 5. Cost Summary

- Total BilledCost: ${total_billed_cost:.6f}
- Total EffectiveCost: ${total_effective_cost:.6f}

BilledCost and EffectiveCost are separate measures and should not be mixed.

## 6. Dashboard Visualizations

1. `visualizations/aws_top_services.png`
2. `visualizations/aws_region_costs.png`
3. `visualizations/aws_daily_cost_trend.png`

## 7. Conclusion

The AWS cost analysis identifies the services, region categories and dates
with the highest recorded costs in the historical sample dataset.

These insights can help identify areas for further cost investigation.
The dataset represents December 2018 public AWS CUR sample data,
not current AWS account billing.
"""

    report_file = PROJECT_ROOT / "reports" / "aws_cost_insights_day4.md"
    report_file.write_text(report, encoding="utf-8")

    print(f"Created: {report_file}")


def main():
    print("Loading AWS cost analysis CSV files...")

    services, regions, daily = load_analysis_files()

    create_service_chart(services)
    create_region_chart(regions)
    create_daily_chart(daily)

    create_cost_insights(services, regions, daily)

    print("\nAll Day 4 visualizations and insights generated successfully.")


if __name__ == "__main__":
    main()
