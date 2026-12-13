
-- 1. Total Cloud Cost
SELECT
    SUM(cost) AS total_cloud_cost
FROM cloud_costs;


-- 2. Daily Cloud Cost
SELECT
    usage_date,
    SUM(cost) AS daily_cost
FROM cloud_costs
GROUP BY usage_date
ORDER BY usage_date;


-- 3. Monthly Cloud Cost
SELECT
    DATE_TRUNC('month', usage_date) AS month,
    SUM(cost) AS monthly_cost
FROM cloud_costs
GROUP BY DATE_TRUNC('month', usage_date)
ORDER BY month;


-- 4. Service-wise Cloud Cost
SELECT
    service_name,
    SUM(cost) AS total_service_cost
FROM cloud_costs
GROUP BY service_name
ORDER BY total_service_cost DESC;


-- 5. Cloud Provider-wise Cost
SELECT
    cloud_provider,
    SUM(cost) AS total_provider_cost
FROM cloud_costs
GROUP BY cloud_provider
ORDER BY total_provider_cost DESC;
