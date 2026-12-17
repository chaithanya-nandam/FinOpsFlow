
import duckdb

con = duckdb.connect("data/finops.duckdb", read_only=True)

print("\nPROVIDER-WISE COST ANALYSIS")

provider_query = """
SELECT
    cloud_provider,
    currency,
    COUNT(*) AS total_records,
    ROUND(SUM(cost), 2) AS total_cost
FROM unified_cloud_costs
GROUP BY cloud_provider, currency
ORDER BY total_cost DESC
"""

print(con.execute(provider_query).fetchdf().to_string(index=False))

print("\nTOP 10 SERVICES BY CLOUD PROVIDER")

service_query = """
SELECT
    cloud_provider,
    service_name,
    currency,
    COUNT(*) AS total_records,
    ROUND(SUM(cost), 2) AS total_cost
FROM unified_cloud_costs
GROUP BY cloud_provider, service_name, currency
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY cloud_provider
    ORDER BY SUM(cost) DESC
) <= 10
ORDER BY cloud_provider, total_cost DESC
"""

print(con.execute(service_query).fetchdf().to_string(index=False))

print("\nDATE VALIDATION")

date_query = """
SELECT
    cloud_provider,
    MIN(usage_date) AS earliest_date,
    MAX(usage_date) AS latest_date,
    COUNT(*) FILTER (WHERE usage_date IS NULL) AS missing_dates
FROM unified_cloud_costs
GROUP BY cloud_provider
"""

print(con.execute(date_query).fetchdf().to_string(index=False))

con.close()
