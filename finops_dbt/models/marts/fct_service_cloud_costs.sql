{{ config(materialized='view') }}

SELECT
    ProviderName,
    ServiceName,
    ServiceCategory,
    BillingCurrency,
    COUNT(*) AS record_count,
    SUM(BilledCost) AS total_billed_cost,
    SUM(EffectiveCost) AS total_effective_cost

FROM {{ ref('fct_unified_cloud_costs') }}

GROUP BY
    ProviderName,
    ServiceName,
    ServiceCategory,
    BillingCurrency