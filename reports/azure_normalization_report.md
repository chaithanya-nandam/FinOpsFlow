# Azure FOCUS-Aligned Normalization and Validation Report

## 1. Project Information

- **Project:** FinOpsFlow – Cloud Cost Intelligence & Unit Economics Engine
- **Cloud Provider:** Microsoft Azure
- **Task:** Azure Cost Dataset Normalization
- **Source Dataset:** `data/raw/azure/EA-Cost-Actual.csv`
- **Output Dataset:** `data/processed/azure/azure_costs_focus.parquet`
- **Normalization Script:** `backend/normalization/azure_normalization.py`
- **Database:** DuckDB

## 2. Dataset Summary

| Metric | Result |
|---|---:|
| Source records | 135,253 |
| Normalized records | 135,253 |
| Source columns | 55 |
| Normalized columns | 27 |
| Currency | USD |
| Total Billed Cost | 35,445.85903 |
| Total Effective Cost (proxy) | 35,445.85903 |

## 3. Pricing Model Analysis

| Pricing Model | Records |
|---|---:|
| OnDemand | 134,547 |
| Reservation | 618 |
| SavingsPlan | 66 |
| Spot | 22 |
| **Total** | **135,253** |

## 4. Charge Type Analysis

| Charge Type | Pricing Model | Records | Total Cost (USD) |
|---|---|---:|---:|
| Purchase | Reservation | 1 | 20.640000 |
| Usage | OnDemand | 134,547 | 35,420.769529 |
| Usage | Reservation | 617 | 0.000000 |
| Usage | SavingsPlan | 66 | 0.000000 |
| Usage | Spot | 22 | 4.449501 |
| **Total** | | **135,253** | **35,445.859030** |

## 5. Validation Results

| Validation Check | Expected | Actual | Status |
|---|---:|---:|---|
| Total records | 135,253 | 135,253 | PASS |
| Total BilledCost | 35,445.85903 | 35,445.85903 | PASS |
| Total EffectiveCost | 35,445.85903 | 35,445.85903 | PASS |
| Missing usage dates | 0 | 0 | PASS |
| Missing service names | 0 | 0 | PASS |

## 6. Normalization Decisions

- Parsed Azure billing and usage dates using MM/DD/YYYY.
- Mapped Azure service names from ConsumedService.
- Mapped Azure region information from ResourceLocation.
- Preserved original cost values, including zero and negative costs.
- Mapped ReservationId for Reservation pricing.
- Mapped benefitId for SavingsPlan pricing.
- Retained PricingModel as an Azure-specific field.
- Used CostInBillingCurrency as a documented EffectiveCost proxy.

## 7. Limitations

- The source is an Actual Cost export, not an amortized-cost export.
- EffectiveCost is therefore a proxy and is not independently verified amortized cost.
- ListCost and InvoiceIssuer are unavailable in the source and remain NULL.
- CommitmentDiscountStatus is unavailable and remains NULL.
- ChargePeriodEnd uses the same date as ChargePeriodStart because the source has daily usage granularity.
- The mapping is a FOCUS-aligned prototype, not certified full FOCUS 1.0 compliance.

## 8. Final Result

The Azure dataset was normalized into Parquet format using DuckDB.

All 135,253 source records were preserved. The normalized dataset retained the original total billed cost of USD 35,445.85903, with zero missing usage dates and zero missing service names.

The normalized Parquet dataset is ready for further integration and analytical modelling in the FinOpsFlow dbt project, subject to the documented mapping limitations.
