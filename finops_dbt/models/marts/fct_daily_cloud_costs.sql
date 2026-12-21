{{ config(materialized='view') }}

SELECT
    ProviderName,
    CAST(ChargePeriodStart AS DATE) AS usage_date,
    BillingCurrency,
    COUNT(*) AS record_count,
    SUM(BilledCost) AS total_billed_cost,
    SUM(EffectiveCost) AS total_effective_cost

FROM {{ ref('fct_unified_cloud_costs') }}

GROUP BY
    ProviderName,
    CAST(ChargePeriodStart AS DATE),
    BillingCurrency