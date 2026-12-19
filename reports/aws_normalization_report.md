# AWS FOCUS-Aligned Normalization Report

## Dataset
- Source: `aws_cur_processed.parquet`
- Output: `aws_cur_focus.parquet`
- Source rows: 91264
- Unused commitment rows added: 3
- Normalized rows: 91267
- Output columns: 28

## Cost Summary
- BilledCost total: 408.3759924354
- EffectiveCost total: 539.8499667354
- Expected AWS amortized cost reference: 539.8499667354
- EffectiveCost reconciliation difference: 0E-10
- ListCost total: 580.76207306740

## Currency Standardization
- Currency codes: {'USD': 91267}
- Missing or invalid currency values: 0
- Currency handling: Trimmed whitespace and converted codes to uppercase; validated three-letter alphabetic format.

## Commitment Validation
- Used commitment rows: 6767
- Unused commitment rows: 3

## Validation
- Missing BilledCost values: 0
- Missing EffectiveCost values: 0
- Parquet read-back rows: 91267
- Read-back verification: PASSED

## Known Limitations
- Currency validation checks format only; it does not verify official ISO 4217 assignment.
- ContractedCost is not yet mapped.
- BillingAccountName and ChargeClass are unavailable.
- ListCost uses a fallback to BilledCost when public on-demand cost is missing. This is not a verified list price.
- ChargeCategory and ServiceCategory are prototype mappings.
- Unused commitment rows are generated from AWS CUR unused fee fields and require FOCUS semantic validation.
- Strict FOCUS 1.0 compliance has not been established.
