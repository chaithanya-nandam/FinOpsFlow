
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "data" / "finops.duckdb"
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "aws" / "synthetic_aws_cur_sample.csv"

con = duckdb.connect(str(DB_PATH))

con.execute(f"""
    CREATE OR REPLACE TABLE aws_costs AS
    SELECT *
    FROM read_csv_auto('{CSV_PATH.as_posix()}')
""")

print("AWS DATA LOADED INTO DUCKDB")

print("\nTOTAL RECORDS")
print(con.execute("SELECT COUNT(*) FROM aws_costs").fetchone()[0])

print("\nTOTAL AWS COST")
print(con.execute("""
    SELECT SUM(line_item_unblended_cost)
    FROM aws_costs
""").fetchone()[0])

print("\nCOST BY AWS SERVICE")
print(con.execute("""
    SELECT
        line_item_product_code,
        SUM(line_item_unblended_cost) AS total_cost
    FROM aws_costs
    GROUP BY line_item_product_code
    ORDER BY total_cost DESC
""").fetchdf())

con.close()
