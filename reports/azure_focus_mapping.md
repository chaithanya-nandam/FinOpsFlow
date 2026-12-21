# Azure FOCUS-Aligned Field Mapping Report

## 1. Dataset Information

- **Cloud Provider:** Microsoft Azure
- **Source Dataset:** `EA-Cost-Actual.csv`
- **Normalized Dataset:** `azure_costs_focus.parquet`
- **Source Records:** 135,253
- **Currency:** USD

## 2. Field Mapping

| Normalized Field | Azure Source Field | Mapping |
|---|---|---|
| ProviderName | Constant | Azure |
| BillingAccountId | BillingAccountId | Direct mapping |
| BillingCurrency | BillingCurrencyCode | Direct mapping |
| BillingPeriodStart | BillingPeriodStartDate | Parsed using MM/DD/YYYY |
| BillingPeriodEnd | BillingPeriodEndDate | Parsed using MM/DD/YYYY |
| ChargeCategory | ChargeType | Direct mapping |
| ChargeDescription | MeterName, ProductName | MeterName with ProductName fallback |
| ChargePeriodStart | Date | Parsed using MM/DD/YYYY |
| ChargePeriodEnd | Date | Same date used for daily-granularity data |
| BilledCost | CostInBillingCurrency | Direct mapping |
| EffectiveCost | CostInBillingCurrency | Actual billed cost used as a documented proxy |
| ListCost | Not available | NULL |
| InvoiceIssuer | Not available | NULL |
| PricingQuantity | Quantity | Direct mapping |
| PricingUnit | UnitOfMeasure | Direct mapping |
| ProviderName_Source | Constant | Microsoft Azure |
| Publisher | PublisherName | Direct mapping |
| ServiceName | ConsumedService | Direct mapping |
| ServiceCategory | ServiceFamily | Direct mapping |
| SubAccountId | SubscriptionId | Direct mapping |
| ResourceId | ResourceId | Direct mapping |
| RegionId | ResourceLocation | Direct mapping |
| SkuId | MeterId | Direct mapping |
| SkuPriceId | PartNumber | Direct mapping |
| AvailabilityZone | AvailabilityZone | Direct mapping |
| CommitmentDiscountId | ReservationId / benefitId | Selected according to PricingModel |
| CommitmentDiscountStatus | Not available | NULL |
| PricingModel | PricingModel | Retained as an Azure-specific field |

## 3. Commitment Identifier Logic

- Reservation pricing uses `ReservationId`.
- SavingsPlan pricing uses `benefitId`.
- OnDemand and Spot pricing have no commitment identifier in this mapping.

## 4. Important Mapping Decisions

- All original records are retained, including zero-cost and negative-cost records.
- Azure dates are parsed using the `MM/DD/YYYY` format.
- `ResourceLocation` is used for RegionId because it has no missing values in the source dataset.
- `ConsumedService` is used for ServiceName because it has no missing values.
- Missing optional fields are retained as NULL rather than populated with invented values.
- EffectiveCost uses CostInBillingCurrency as a proxy because an amortized-cost field is not available in the supplied Actual Cost export.
- ChargePeriodEnd uses the same date as ChargePeriodStart because the source contains daily-granularity usage dates.

## 5. Compliance Note

This is a FOCUS-aligned prototype mapping for the FinOpsFlow project. It is not a claim of complete or formally certified FOCUS 1.0 compliance. Field semantics and unavailable source attributes require further review.
