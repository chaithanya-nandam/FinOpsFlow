
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "data" / "finops.duckdb"
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "azure" / "EA-Cost-Actual.csv"

con = duckdb.connect(str(DB_PATH))

con.execute(f"""
    CREATE OR REPLACE TABLE azure_costs AS
    SELECT *
    FROM read_csv_auto('{CSV_PATH.as_posix()}')
""")

print("AZURE DATA LOADED INTO DUCKDB")

print("\nTOTAL RECORDS")
print(con.execute("""
    SELECT COUNT(*) FROM azure_costs
""").fetchone()[0])

print("\nCOST BY CURRENCY")
print(con.execute("""
    SELECT
        BillingCurrencyCode,
        SUM(CostInBillingCurrency) AS total_cost
    FROM azure_costs
    GROUP BY BillingCurrencyCode
    ORDER BY BillingCurrencyCode
""").fetchdf())

print("\nTOP 10 AZURE SERVICES BY CURRENCY")
print(con.execute("""
    SELECT
        BillingCurrencyCode,
        ConsumedService,
        SUM(CostInBillingCurrency) AS total_cost
    FROM azure_costs
    GROUP BY BillingCurrencyCode, ConsumedService
    ORDER BY total_cost DESC
    LIMIT 10
""").fetchdf())

con.close()
