# AWS FOCUS Validation Report

## Dataset Summary
- Source rows: 91264
- Normalized rows: 91267
- Normalized columns: 28

## Validation Results
- Required columns: PASSED – Missing columns: []
- Required field missing values: PASSED – Total missing values: 0
- Source exact duplicate records: PASSED – Source duplicate rows: 0; identical normalized projections: 373
- Currency format: PASSED – Invalid currency values: 0
- Currency consistency: PASSED – Observed currencies: ['USD']
- Charge period dates: PASSED – Missing dates: 0; reversed periods: 0
- Cost values: PASSED – Missing BilledCost: 0; Missing EffectiveCost: 0
- BilledCost reconciliation: PASSED – Normalized: 408.3759924354; Source: 408.3759924354; Expected: 408.3759924354
- EffectiveCost reconciliation: PASSED – Actual: 539.8499667354; Expected: 539.8499667354
- Account-level cost reconciliation: PASSED – Accounts: 2; Total: 408.3759924354
- Service-level cost reconciliation: PASSED – Services: 16; Total: 408.3759924354

## Cost Summary
- Source BilledCost: 408.3759924354
- Normalized BilledCost: 408.3759924354
- Normalized EffectiveCost: 539.8499667354
- Expected EffectiveCost: 539.8499667354
- Negative BilledCost rows: 0
- Negative EffectiveCost rows: 0

## Duplicate Analysis
- Exact duplicates in source: 0
- Identical normalized projections: 373
- Normalized projections are not automatically treated as source duplicates.

## Account-Level Costs
- 011254002932: 38.2834714741
- 836060457634: 370.0925209613

## Service-Level Costs
- AWS Budgets: 0E-10
- AWS CloudTrail: 0E-10
- AWS Config: 2.1110000000
- AWS Glue: 0E-10
- AWS Key Management Service: 0E-10
- Amazon Athena: 0.0029500000
- Amazon Elastic Compute Cloud: 364.6915250225
- Amazon Glacier: 0E-10
- Amazon GuardDuty: 0.4934634276
- Amazon QuickSight: 40.5806452668
- Amazon Relational Database Service: 0.2245117185
- Amazon Simple Notification Service: 0E-10
- Amazon Simple Queue Service: 0E-10
- Amazon Simple Storage Service: 0.2713200000
- AmazonCloudWatch: 0E-10
- CloudWatch Events: 0.0005770000

## Overall Status
- Passed checks: 11
- Failed checks: 0
- Result: PASSED

## Notes
- Negative costs are reported separately, not automatically rejected.
- Duplicate validation compares complete original AWS source records.
- Different source records can become identical after normalization.
- Account and service totals are reconciled against BilledCost.
- This validation does not establish strict FOCUS 1.0 compliance.