
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = PROJECT_ROOT / "data" / "csv" / "cloud_costs.csv"
PARQUET_PATH = PROJECT_ROOT / "data" / "parquet" / "cloud_costs.parquet"

con = duckdb.connect()

con.execute(f"""
COPY (
    SELECT *
    FROM read_csv_auto('{CSV_PATH.as_posix()}')
)
TO '{PARQUET_PATH.as_posix()}'
(FORMAT PARQUET)
""")

print("CSV converted to Parquet successfully!")
print("Parquet file:", PARQUET_PATH)

con.close()
