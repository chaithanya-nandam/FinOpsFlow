\# Week 3 Day 2 â€“ AWS Cost Reconciliation and Pricing Investigation



\## Objective

Investigate AWS pricing fields, verify cost reconciliation, and identify unresolved FOCUS schema mapping issues.



\## Dataset Summary

\- Source rows: 91,264

\- Normalized rows: 91,267

\- Normalized columns: 30

\- Currency: USD

\- Source: Historical public AWS CUR sample



\## Cost Reconciliation

| Metric | Amount (USD) | Result |

|---|---:|---|

| Source BilledCost | 408.3759924354 | PASSED |

| Normalized BilledCost | 408.3759924354 | PASSED |

| Expected EffectiveCost | 539.8499667354 | PASSED |

| Actual EffectiveCost | 539.8499667354 | PASSED |



\- Account-level reconciliation: 2 accounts, PASSED.

\- Service-level reconciliation: 16 services, PASSED.

\- AWS cost validation: 11 passed, 0 failed.



\## Pricing Investigation



| Line Item Type | Pricing Term | Rows | Unblended Cost | Public Cost |

|---|---|---:|---:|---:|

| DiscountedUsage | Reserved | 6,767 | 0.000000 | 336.201800 |

| RIFee | Blank | 9 | 152.296800 | 0.000000 |

| Usage | Blank | 19,427 | 25.685003 | 13.100923 |

| Usage | OnDemand | 65,061 | 230.394189 | 231.459350 |



Additional totals:

\- Public on-demand cost: 580.762073

\- Rate multiplied by quantity: 382.690990

\- BilledCost: 408.3759924354



\## ContractedCost Investigation



The historical AWS CUR dataset does not contain a direct ContractedCost field.



Investigated fields:

\- line\_item\_unblended\_cost

\- line\_item\_unblended\_rate

\- pricing\_public\_on\_demand\_cost

\- pricing\_public\_on\_demand\_rate

\- reservation\_effective\_cost



The investigated fields do not provide one reliable formula for ContractedCost across all line item types. Therefore, ContractedCost remains unresolved. No unsupported estimate was inserted.



\## Remaining FOCUS Limitations



\- ContractedCost is missing.

\- BillingAccountName is null for all 91,267 rows.

\- ChargeClass is null for all 91,267 rows.

\- PricingUnit is null for 19,439 rows.

\- ListCost fallback to BilledCost is not independently verified as true list pricing.

\- Strict FOCUS 1.0 compliance has not been established.



\## FOCUS Schema Test



\- Passed checks: 9

\- Failed checks: 2

\- Missing mandatory column: ContractedCost

\- Result: PARTIAL / FAILED



\## Conclusion



AWS BilledCost and EffectiveCost reconciliations passed. Account-level and service-level aggregations also reconciled successfully.



The pricing investigation identified limitations in the historical AWS CUR source. Additional source data containing contracted pricing information is required to complete ContractedCost reliably.
