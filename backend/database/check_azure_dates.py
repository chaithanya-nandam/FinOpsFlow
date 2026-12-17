
import duckdb

con = duckdb.connect("data/finops.duckdb", read_only=True)

query = """
SELECT
    COUNT(*) AS total_records,
    MIN(try_strptime(Date, '%m/%d/%Y')) AS min_month_day,
    MAX(try_strptime(Date, '%m/%d/%Y')) AS max_month_day,
    MIN(try_strptime(Date, '%d/%m/%Y')) AS min_day_month,
    MAX(try_strptime(Date, '%d/%m/%Y')) AS max_day_month,
    MIN(BillingPeriodStartDate) AS min_billing_period,
    MAX(BillingPeriodStartDate) AS max_billing_period
FROM azure_costs
"""

print(con.execute(query).fetchdf().to_string(index=False))

con.close()
