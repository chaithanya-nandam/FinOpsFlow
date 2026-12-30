# AWS FOCUS-Aligned Normalization Report

## Dataset

- Source: `aws_cur_processed.parquet`
- Output: `aws_cur_focus.parquet`
- Source rows: 91264
- Unused commitment rows added: 3
- Normalized rows: 91267
- Output columns: 30

## Cost Summary

- BilledCost total: 408.3759924354
- EffectiveCost total: 539.8499667354
- Expected AWS amortized cost reference: 539.8499667354
- EffectiveCost reconciliation difference: 0E-10
- ListCost total: 580.76207306740

## Currency Standardization

- Currency codes: {'USD': 91267}
- Missing or invalid currency values: 0
- Currency handling: Trimmed whitespace, converted codes to uppercase, and checked three-letter format.

## Commitment Validation

- Used commitment rows: 6767
- Unused commitment rows: 3

## Required Field Analysis

- Missing BilledCost values: 0
- Missing EffectiveCost values: 0
- Missing ListCost values: 0
- Null BillingAccountName values: 91267
- Null ChargeClass values: 91267

## FOCUS Column Handling

- BillingAccountName: Column added as String. The source CUR does not provide an account display name.
- ChargeClass: Column added as String. Null values are retained because the source does not identify previous-period corrections.
- ListCost: Source public on-demand cost is retained, including explicit zero values on RIFee records.
- ContractedCost: Unresolved. No verified mapping has been established.
- PricingUnit: Source values are retained; blank source values remain null.

## Read-back Verification

- Parquet read-back rows: 91267
- Parquet read-back columns: 30
- Read-back verification: PASSED

## Known Limitations

- ContractedCost is a mandatory FOCUS 1.0 column and remains unresolved.
- BillingAccountName is null because the source dataset does not provide the display name.
- ChargeClass cannot identify corrections to previously invoiced periods from the available source fields.
- ListCost fallback to BilledCost is not a verified list-price calculation.
- The generated unused commitment rows retain the source RIFee ListCost value; this does not independently verify a list price for unused commitment capacity.
- PricingUnit is missing on some source records.
- Currency validation checks format only, not official ISO 4217 assignment.
- ChargeCategory and ServiceCategory are prototype mappings.
- Strict FOCUS 1.0 compliance has not been established.
