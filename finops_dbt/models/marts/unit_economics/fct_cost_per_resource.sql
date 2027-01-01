{{ config(materialized='view') }}

SELECT
    ProviderName,
    ResourceId,
    ServiceName,
    ServiceCategory,
    BillingCurrency,
    COUNT(*) AS record_count,
    ROUND(SUM(EffectiveCost), 2) AS total_effective_cost,
    ROUND(SUM(BilledCost), 2) AS total_billed_cost
FROM {{ ref('fct_unified_cloud_costs') }}
GROUP BY
    ProviderName,
    ResourceId,
    ServiceName,
    ServiceCategory,
    BillingCurrency
