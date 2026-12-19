# AWS CUR to FOCUS 1.0 Mapping

## Source Dataset

- File: aws_cur_processed.parquet
- Rows: 91264
- Source columns: 127
- Source format: Parquet
- Source data types: String
- Currency observed: USD
- Billing period: December 2018
## FOCUS 1.0 Column Mapping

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
| PricingUnit | pricing_unit | Direct, may be missing |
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
| ContractedCost | No proven direct equivalent | Unresolved |

## Fields Requiring Additional Information

| FOCUS Column | Reason |
|---|---|
| BillingAccountName | Account name is not available |
| ChargeClass | Source does not provide a reliable value |
| ContractedCost | No proven direct equivalent |
| ListCost | Public on-demand pricing is missing for some records |

## Mapping Notes

- Source Parquet stores all columns as strings.
- Numeric cost and quantity fields require decimal conversion.
- Date fields require timestamp conversion.
- ChargeCategory and ServiceCategory require explicit mapping rules.
- EffectiveCost requires reservation amortization logic.
- Blank source values must be handled during normalization.
- This mapping does not establish strict FOCUS 1.0 compliance.


## Day 2 Normalization Implementation

- Created `backend/normalization/aws_normalization.py`.
- Read AWS source data from Parquet.
- Converted billing and charge period dates into timezone-aware timestamps.
- Converted currency codes to uppercase and validated their three-letter format.
- Converted cost and quantity fields into Decimal values.
- Generated `aws_cur_focus.parquet`.
- Added 3 unused Reserved Instance commitment cost records.
- Verified normalized Parquet read-back successfully.

### Final Normalization Results

- Source rows: 91,264
- Normalized rows: 91,267
- Output columns: 28
- Currency: USD
- Missing or invalid currency values: 0
- BilledCost total: 408.3759924354
- EffectiveCost total: 539.8499667354
- EffectiveCost reconciliation difference: 0

