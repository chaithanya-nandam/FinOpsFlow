
# AWS CUR to FOCUS 1.0 Mapping

## 1. Source Dataset

- File: aws_cur_processed.parquet
- Rows: 91,264
- Source columns: 127
- Source format: Parquet
- Source data types: String
- Currency observed: USD
- Billing period: December 2018
- Billing type: Anniversary

## 2. FOCUS 1.0 Column Mapping

| FOCUS Column | AWS Source Column | Mapping Method |
|---|---|---|
| BillingAccountId | bill_payer_account_id | Direct |
| BillingCurrency | line_item_currency_code | Direct |
| BillingPeriodStart | bill_billing_period_start_date | Date conversion |
| BillingPeriodEnd | bill_billing_period_end_date | Date conversion |
| ChargeDescription | line_item_line_item_description | Direct |
| ChargePeriodStart | line_item_usage_start_date | Date conversion |
| ChargePeriodEnd | line_item_usage_end_date | Date conversion |
| BilledCost | line_item_unblended_cost | Decimal conversion |
| InvoiceIssuer | line_item_legal_entity | Direct |
| PricingQuantity | line_item_usage_amount | Decimal conversion |
| PricingUnit | pricing_unit | Direct; may be missing |
| ServiceName | product_product_name | Direct |
| SubAccountId | line_item_usage_account_id | Direct |
| ResourceId | line_item_resource_id | Direct |
| RegionId | product_region | Direct |
| SkuId | product_sku | Direct |
| SkuPriceId | pricing_rate_id | Direct |
| AvailabilityZone | line_item_availability_zone | Direct |
| CommitmentDiscountId | reservation_reservation_a_r_n | Direct |
| Provider | AWS | Constant |
| Publisher | AWS | Constant |
| ChargeCategory | line_item_line_item_type | Derived mapping |
| ServiceCategory | AWS service classification | Derived mapping |
| EffectiveCost | AWS reservation and unblended cost fields | Derived calculation |
| ListCost | pricing_public_on_demand_cost | Partial mapping |

## 3. Fields Requiring Additional Information

| FOCUS Column | Status | Reason |
|---|---|---|
| BillingAccountName | Unresolved | No verified account-name source identified |
| ChargeClass | Unresolved | No reliable correction classification source identified |
| ListCost | Partially mapped | Three generated unused commitment rows have no verified list price |
| PricingUnit | Partially mapped | 19,439 normalized records contain null values |
| ContractedUnitPrice | Not mapped | No verified contracted unit price source identified |

Note: ContractedCost is not a FOCUS 1.0 column. ContractedUnitPrice is a conditional FOCUS column.

## 4. Mapping Notes

- Source Parquet stores all columns as strings.
- Numeric cost and quantity fields require decimal conversion.
- Date fields require timestamp conversion.
- ChargeCategory and ServiceCategory use prototype mapping rules.
- EffectiveCost requires reservation amortization logic.
- Blank source values are handled during normalization.
- BillingAccountId represents the payer account.
- SubAccountId represents the usage account.
- Missing source information is not replaced with invented values.
- This mapping does not establish strict FOCUS 1.0 compliance.

## 5. Day 2 Normalization Implementation

- Created backend/normalization/aws_normalization.py.
- Read AWS source data from Parquet.
- Converted billing and charge period dates into timezone-aware timestamps.
- Standardized currency codes to uppercase.
- Converted costs and quantities into Decimal values.
- Generated data/processed/aws/aws_cur_focus.parquet.
- Added 3 unused Reserved Instance commitment cost records.
- Verified normalized Parquet read-back.

### Normalization Results

| Metric | Result |
|---|---:|
| Source rows | 91,264 |
| Normalized rows | 91,267 |
| Output columns | 28 |
| Currency | USD |
| Missing or invalid currency values | 0 |
| BilledCost total | 408.3759924354 |
| EffectiveCost total | 539.8499667354 |
| Expected EffectiveCost | 539.8499667354 |
| EffectiveCost reconciliation difference | 0 |

## 6. Day 3 AWS Validation

Created backend/validation/aws_validation.py.

Validation checks completed:

- Required normalized columns.
- Required field missing values.
- Source exact duplicate records.
- Currency format and consistency.
- Charge period dates.
- Missing cost values.
- BilledCost reconciliation.
- EffectiveCost reconciliation.
- Account-level cost aggregation.
- Service-level cost aggregation.

### Day 3 Results

- Passed checks: 11
- Failed checks: 0
- Source exact duplicate rows: 0
- Identical normalized projections: 373
- Missing required values: 0
- Invalid currency values: 0
- BilledCost total: 408.3759924354
- EffectiveCost total: 539.8499667354
- Account groups in the original validation: 2 subaccounts
- Service groups: 16
- Overall validation: PASSED

The 373 identical normalized projections are not source duplicate records.

## 7. Day 4 FOCUS Schema Investigation

Created backend/validation/aws_focus_schema_test.py.

### Schema Test Results

- Mandatory FOCUS columns expected: 20
- Mandatory columns present: 18
- Missing columns: BillingAccountName and ChargeClass
- Data type errors: 0
- ListCost null records: 3
- PricingUnit null records: 19,439
- Billing account groups: 1
- Subaccount groups: 2
- Service groups: 16

### Additional Source Investigation

AWS source line-item types:

| Line-item type | Rows |
|---|---:|
| Usage | 84,488 |
| DiscountedUsage | 6,767 |
| RIFee | 9 |
| Total | 91,264 |

- Billing type: Anniversary
- Billing period: December 1, 2018 to January 1, 2019.
- All source records belong to the same billing period.
- No explicit correction, credit, refund, adjustment, amendment, or revision columns were identified in the inspected source schema.

### Day 4 Findings

1. BillingAccountId maps to bill_payer_account_id.
2. SubAccountId maps to line_item_usage_account_id.
3. BillingAccountName remains unresolved.
4. ChargeClass remains unresolved because correction classification cannot be established from the available source fields.
5. Three generated unused commitment rows have null ListCost.
6. PricingUnit nullability requires further conditional validation.
7. Account and service cost aggregation checks passed.

### Day 4 Schema Test Outcome

- Passed checks: 5
- Failed checks: 2
- Overall: PARTIAL / FAILED

The failed checks are mandatory column presence and ListCost null validation.

## 8. Current Limitations

- BillingAccountName is not mapped.
- ChargeClass is not mapped.
- Three ListCost values remain unresolved.
- PricingUnit nullability has not been fully validated.
- ContractedUnitPrice is not mapped.
- ChargeCategory and ServiceCategory are prototype mappings.
- Strict FOCUS 1.0 conformance has not been established.
- Azure data has not yet been integrated into this AWS normalization pipeline.

## 9. Output Files

- backend/normalization/aws_normalization.py
- backend/validation/aws_validation.py
- backend/validation/aws_focus_schema_test.py
- data/processed/aws/aws_cur_focus.parquet
- reports/aws_normalization_report.md
- reports/aws_validation_report.md
- reports/aws_focus_schema_test.md

## 10. FOCUS Reference

FOCUS 1.0 Cost and Usage Specification:

https://focus.finops.org/docs/specification/v1-0/columns/
