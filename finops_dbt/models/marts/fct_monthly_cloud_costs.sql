{{ config(materialized='view') }}

SELECT
    ProviderName,
    DATE_TRUNC('month', ChargePeriodStart)::DATE AS month_start,
    BillingCurrency,
    COUNT(*) AS record_count,
    SUM(BilledCost) AS total_billed_cost,
    SUM(EffectiveCost) AS total_effective_cost

FROM {{ ref('fct_unified_cloud_costs') }}

GROUP BY
    ProviderName,
    DATE_TRUNC('month', ChargePeriodStart)::DATE,
    BillingCurrency