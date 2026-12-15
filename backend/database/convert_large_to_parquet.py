
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = PROJECT_ROOT / "data" / "csv" / "cloud_costs_large.csv"
PARQUET_PATH = PROJECT_ROOT / "data" / "parquet" / "cloud_costs_large.parquet"

PARQUET_PATH.parent.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()

con.execute(f"""
    COPY (
        SELECT *
        FROM read_csv_auto('{CSV_PATH.as_posix()}')
    )
    TO '{PARQUET_PATH.as_posix()}'
    (FORMAT PARQUET)
""")

csv_count = con.execute(
    f"SELECT COUNT(*) FROM read_csv_auto('{CSV_PATH.as_posix()}')"
).fetchone()[0]

parquet_count = con.execute(
    f"SELECT COUNT(*) FROM read_parquet('{PARQUET_PATH.as_posix()}')"
).fetchone()[0]

print("CSV to Parquet conversion successful!")
print("CSV Records:", csv_count)
print("Parquet Records:", parquet_count)
print("Parquet File:", PARQUET_PATH)

con.close()
