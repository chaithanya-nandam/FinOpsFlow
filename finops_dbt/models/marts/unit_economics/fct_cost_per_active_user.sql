{{ config(materialized='view') }}

WITH daily_cloud_cost AS (
    SELECT
        ProviderName,
        CAST(ChargePeriodStart AS DATE) AS usage_date,
        BillingCurrency,
        SUM(EffectiveCost) AS total_effective_cost,
        SUM(BilledCost) AS total_billed_cost
    FROM {{ ref('fct_unified_cloud_costs') }}
    GROUP BY
        ProviderName,
        CAST(ChargePeriodStart AS DATE),
        BillingCurrency
),

daily_users AS (
    SELECT
        CAST(activity_date AS DATE) AS activity_date,
        daily_active_users
    FROM read_csv_auto('../data/processed/dau/dau_data.csv')
)

SELECT
    c.ProviderName,
    c.usage_date,
    c.BillingCurrency,
    c.total_effective_cost,
    c.total_billed_cost,
    u.daily_active_users,
    ROUND(
        c.total_effective_cost / NULLIF(u.daily_active_users, 0),
        4
    ) AS cost_per_active_user
FROM daily_cloud_cost c
INNER JOIN daily_users u
    ON c.usage_date = u.activity_date
