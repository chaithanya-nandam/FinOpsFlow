
CREATE OR REPLACE VIEW unified_cloud_costs AS

SELECT
    'AWS' AS cloud_provider,
    CAST(line_item_usage_start_date AS DATE) AS usage_date,
    line_item_product_code AS service_name,
    line_item_unblended_cost AS cost,
    line_item_currency_code AS currency
FROM aws_costs

UNION ALL

SELECT
    'Azure' AS cloud_provider,
    CAST(try_strptime(Date, '%m/%d/%Y') AS DATE) AS usage_date,
    ConsumedService AS service_name,
    CostInBillingCurrency AS cost,
    BillingCurrencyCode AS currency
FROM azure_costs;
