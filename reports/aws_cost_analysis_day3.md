# Week 3 – Day 3: AWS Cost Analysis Report

## 1. Objective

Develop AWS cost analysis using the normalized AWS FOCUS Parquet dataset. The analysis covers:

- Service-wise cost analysis
- Region-wise cost analysis
- Daily cost analysis

## 2. Dataset Summary

- Source file: `data/processed/aws/aws_cur_focus.parquet`
- Total records: 91,267
- Currency: USD
- AWS services: 16
- Regions: 18
- Analysis period: 1 December 2018 to 31 December 2018
- Missing values in required analysis columns: 0

## 3. Service-wise Cost Analysis

Costs were grouped by `ServiceName`.

Top services by BilledCost:

| AWS Service | BilledCost (USD) |
|---|---:|
| Amazon Elastic Compute Cloud | 364.691525 |
| Amazon QuickSight | 40.580645 |
| AWS Config | 2.111000 |
| Amazon GuardDuty | 0.493463 |
| Amazon Simple Storage Service | 0.271320 |

Amazon Elastic Compute Cloud recorded the highest BilledCost.

Output: `reports/aws_analytics/aws_service_cost_analysis.csv`

## 4. Region-wise Cost Analysis

Costs were grouped by `RegionId`.

Top regions/categories by BilledCost:

| Region | BilledCost (USD) |
|---|---:|
| us-east-1 | 367.410552 |
| global | 40.580645 |
| us-east-2 | 0.232868 |
| eu-west-2 | 0.036561 |
| sa-east-1 | 0.014077 |

The `us-east-1` region recorded the highest BilledCost. The `global` category is retained separately and is not treated as a geographic AWS region.

Output: `reports/aws_analytics/aws_region_cost_analysis.csv`

## 5. Daily Cost Analysis

Costs were grouped by the calendar date extracted from `ChargePeriodStart` in UTC.

- Total days analyzed: 31
- Highest daily BilledCost: 160.449167 USD on 1 December 2018.
- Lowest daily BilledCost: 6.900356 USD on 28 December 2018.

Output: `reports/aws_analytics/aws_daily_cost_analysis.csv`

## 6. Cost Reconciliation

The BilledCost totals from all three analyses were compared with the original normalized dataset.

| Calculation | BilledCost (USD) |
|---|---:|
| Dataset total | 408.375992 |
| Service-wise total | 408.375992 |
| Region-wise total | 408.375992 |
| Daily total | 408.375992 |

**Result: PASSED**

All three analysis totals match the dataset BilledCost total.

## 7. EffectiveCost Comparison

The analysis also calculates and exports EffectiveCost separately for services, regions and days.

EffectiveCost is not mixed with BilledCost because the two measures represent different cost calculations.

## 8. Generated Files

Python script:
- `backend/analytics/aws_cost_analysis.py`

CSV reports:
- `reports/aws_analytics/aws_service_cost_analysis.csv`
- `reports/aws_analytics/aws_region_cost_analysis.csv`
- `reports/aws_analytics/aws_daily_cost_analysis.csv`

## 9. Limitations

- The dataset is a historical public AWS CUR sample from December 2018, not current AWS account billing data.
- The analysis uses the available normalized dataset fields.
- The `global` category is not a geographic region.
- The daily analysis groups records by UTC calendar date.
- This analysis does not establish strict FOCUS schema compliance.

## 10. Conclusion

Service-wise, region-wise and daily AWS cost analyses were successfully developed and executed.

All three analyses generated CSV outputs, and their BilledCost totals reconciled with the normalized dataset total of 408.375992 USD.

**Week 3 Day 3 analysis completed successfully.**