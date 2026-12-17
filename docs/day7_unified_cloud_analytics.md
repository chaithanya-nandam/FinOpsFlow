
# Day 7 – Unified Cloud Cost Analytics

## Objective
Create a unified analytics layer in DuckDB to analyze AWS and Azure cloud billing data using a common schema.

## Tasks Completed

1. Created unified_cloud_costs.sql.
2. Combined AWS and Azure billing records using UNION ALL.
3. Standardized provider, usage date, service name, cost, and currency columns.
4. Created the unified_cloud_costs view.
5. Performed provider-wise cost aggregation.
6. Performed service-wise cost analysis.
7. Validated record counts and missing dates.

## Database Results

| Provider | Records | Total Cost |
|---|---:|---:|
| AWS | 5 | $14.00 |
| Azure | 135253 | $35445.86 |
| Total | 135258 | $35459.86 |

Currency: USD

## Top Services

### AWS
- AmazonEC2: $7.00
- AmazonRDS: $3.75
- AmazonS3: $3.25

### Azure
- Microsoft.Fabric: $20,730.48
- Microsoft.Sql: $4,576.32
- Microsoft.Compute: $3,938.95

## Data Validation

- AWS records: 5
- Azure records: 135253
- Combined records: 135258
- Missing AWS dates: 0
- Missing Azure dates: 0

## Date Interpretation Note

Azure Date values were parsed using MM/DD/YYYY.
The parsed Azure date range is June 1–19, 2024.
AWS usage dates cover December 1, 2026.

The datasets cover different periods. Combined costs should not be interpreted as a same-period comparison.

## Files Created

- analytics/unified_cloud_costs.sql
- backend/database/check_azure_dates.py
- backend/database/test_unified_analytics.py
- docs/day7_unified_cloud_analytics.md

## Conclusion

Successfully created a unified AWS and Azure cloud cost analytics view in DuckDB. Provider-wise and service-wise aggregations were verified, and all 135258 records were available with no missing usage dates.
