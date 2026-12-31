# AWS FOCUS Schema Compatibility Test

Test date: 2026-12-31T15:58:09.405988+00:00

## Dataset Summary

- Parquet file: `aws_cur_focus.parquet`
- Rows: 91267
- Columns: 30
- Mandatory columns present: 20/21

## Schema Checks

- PASSED: Parquet file exists
- FAILED: Mandatory FOCUS columns present
- PASSED: Mandatory column data types
- PASSED: BilledCost non-null check
- FAILED: ContractedCost non-null check
- PASSED: EffectiveCost non-null check
- PASSED: ListCost non-null check
- PASSED: ChargeClass allowed values
- PASSED: Account-level cost aggregation
- PASSED: Subaccount-level cost aggregation
- PASSED: Service-level cost aggregation

## Missing Mandatory Columns

- `ContractedCost`

## Data Type Errors

None

## Mandatory Cost Null Checks

- BilledCost null rows: 0
- EffectiveCost null rows: 0
- ListCost null rows: 0

## Billing Account Name

- Null rows: 91267
- Source account display name is unavailable in the inspected dataset.
- BillingAccountId is not substituted for BillingAccountName.

## Charge Class

- Invalid values: 0
- Allowed values checked: null or Correction.
- Source data does not establish correction status.

## PricingUnit Null Analysis

- Total null PricingUnit rows: 19439

- Purchase: 9
- Usage: 19430

## ContractedCost Source Investigation

- ContractedCost is missing from the normalized Parquet schema.
- No direct ContractedCost source column was identified.
- Unblended cost and public on-demand cost are not assumed to be contracted cost.
- Reservation effective cost is non-zero for DiscountedUsage records only.
- Reservation effective cost is not used as a universal ContractedCost mapping.

### Source Pricing Field Counts

- Original source rows: 91264

- `line_item_unblended_cost`: 91264 non-null, 28933 non-zero
- `line_item_unblended_rate`: 90370 non-null, 28040 non-zero
- `pricing_public_on_demand_cost`: 91264 non-null, 53653 non-zero
- `pricing_public_on_demand_rate`: 90359 non-null, 53654 non-zero

### AWS Line Item Counts

- DiscountedUsage: 6767 rows
- RIFee: 9 rows
- Usage: 84488 rows

- Reservation effective cost total: 230.89553138
- DiscountedUsage reservation effective cost total: 230.89553138
- DiscountedUsage unblended cost total: 0.0
- DiscountedUsage rows with non-zero reservation effective cost: 6767
- RIFee rows contain unblended costs, but reservation effective cost is zero.
- A complete and defensible ContractedCost mapping remains unresolved.

## Cost Summary

- BilledCost total: 408.3759924354
- EffectiveCost total: 539.8499667354
- Billing account groups: 1
- Subaccount groups: 2
- Service groups: 16

## Result

- Passed checks: 9
- Failed checks: 2
- Overall schema compatibility: PARTIAL / FAILED

## Limitations

- ContractedCost remains unresolved because no universal verified source mapping was found.
- BillingAccountName remains null because the source display name is unavailable.
- ChargeClass remains null because correction status is not established.
- PricingUnit nullability requires conditional validation.
- ListCost fallback to BilledCost is not a verified list-price calculation.
- Schema compatibility testing does not establish complete FOCUS conformance.

Reference: FOCUS 1.0 column specification.
https://focus.finops.org/docs/specification/v1-0/columns/
