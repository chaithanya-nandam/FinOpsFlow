# Week 3 Day 5 - AWS Analytics Test Report

## Test Summary

- Total checks: 14
- Passed: 14
- Failed: 0
- Overall result: PASSED

## Test Results

| Test | Status | Details |
|---|---|---|
| Source Parquet file | PASSED | 91267 records loaded |
| Service analysis | PASSED | 16 rows; expected 16 |
| Region analysis | PASSED | 18 rows; expected 18 |
| Daily analysis | PASSED | 31 rows; expected 31 |
| Service analysis record count | PASSED | Expected 91267; actual 91267 |
| Region analysis record count | PASSED | Expected 91267; actual 91267 |
| Daily analysis record count | PASSED | Expected 91267; actual 91267 |
| Service analysis BilledCost reconciliation | PASSED | Source 408.375992; analysis 408.375992 |
| Region analysis BilledCost reconciliation | PASSED | Source 408.375992; analysis 408.375992 |
| Daily analysis BilledCost reconciliation | PASSED | Source 408.375992; analysis 408.375992 |
| Visualization: aws_top_services.png | PASSED | Valid PNG file |
| Visualization: aws_region_costs.png | PASSED | Valid PNG file |
| Visualization: aws_daily_cost_trend.png | PASSED | Valid PNG file |
| Day 4 insights report | PASSED | Report exists |

## Conclusion

All AWS analytics tests passed.

The tests cover the historical December 2018 AWS CUR sample dataset.
