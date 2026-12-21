# AWS FOCUS Schema Compatibility Test

Test date: 2026-12-21T14:18:31.403866+00:00

## Dataset Summary

- Parquet file: `aws_cur_focus.parquet`
- Rows: 91267
- Columns: 28
- Mandatory FOCUS columns present: 18/20

## Schema Checks

- PASSED: Parquet file exists
- FAILED: Mandatory FOCUS columns present
- PASSED: Mandatory column data types
- FAILED: ListCost mandatory null check
- PASSED: Account-level cost aggregation
- PASSED: Subaccount-level cost aggregation
- PASSED: Service-level cost aggregation

## Missing Mandatory Columns

- `BillingAccountName`
- `ChargeClass`

## Data Type Errors

None

## ListCost Null Validation

- Null ListCost rows: 3
- FOCUS requires ListCost values; unresolved rows are not assigned invented prices.

## PricingUnit Null Analysis

- Total null PricingUnit rows: 19439
- ChargeClass column available: False
- Conditional validation status: UNRESOLVED: ChargeClass column is missing

- Purchase: 9
- Usage: 19430

## Cost Summary

- BilledCost total: 408.3759924354
- EffectiveCost total: 539.8499667354
- Billing account groups: 1
- Subaccount groups: 2
- Service groups: 16

## Billing Account Totals

| BillingAccountId | BilledCost |
|---|---:|
| 836060457634 | 408.3759924354 |

## Subaccount Totals

| SubAccountId | BilledCost |
|---|---:|
| 011254002932 | 38.2834714741 |
| 836060457634 | 370.0925209613 |

## Service Totals

| ServiceName | BilledCost |
|---|---:|
| AWS Budgets | 0 |
| AWS CloudTrail | 0 |
| AWS Config | 2.1110000000 |
| AWS Glue | 0 |
| AWS Key Management Service | 0 |
| Amazon Athena | 0.0029500000 |
| Amazon Elastic Compute Cloud | 364.6915250225 |
| Amazon Glacier | 0 |
| Amazon GuardDuty | 0.4934634276 |
| Amazon QuickSight | 40.5806452668 |
| Amazon Relational Database Service | 0.2245117185 |
| Amazon Simple Notification Service | 0 |
| Amazon Simple Queue Service | 0 |
| Amazon Simple Storage Service | 0.2713200000 |
| AmazonCloudWatch | 0 |
| CloudWatch Events | 0.0005770000 |

## Result

- Passed checks: 5
- Failed checks: 2
- Overall schema compatibility: PARTIAL / FAILED

## Limitations

- BillingAccountName and ChargeClass are currently missing.
- ListCost is null for generated unused commitment rows because no verified list price is available.
- PricingUnit nullability cannot be fully validated until ChargeClass is mapped.
- ContractedUnitPrice is conditional and is not treated as mandatory.
- No missing source values or prices are fabricated.
- This test does not establish official FOCUS conformance certification.

Reference: FOCUS 1.0 Cost and Usage column specification.
https://focus.finops.org/docs/specification/v1-0/columns/
