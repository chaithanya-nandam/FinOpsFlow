
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = PROJECT_ROOT / "data" / "csv" / "cloud_costs.csv"
PARQUET_PATH = PROJECT_ROOT / "data" / "parquet" / "cloud_costs.parquet"

con = duckdb.connect()

print("CSV DATA QUERY")
csv_result = con.execute(f"""
    SELECT * FROM read_csv_auto('{CSV_PATH.as_posix()}')
""").fetchdf()

print(csv_result)

print("\nPARQUET DATA QUERY")
parquet_result = con.execute(f"""
    SELECT * FROM read_parquet('{PARQUET_PATH.as_posix()}')
""").fetchdf()

print(parquet_result)

print("\nCSV TOTAL COST:", csv_result["cost"].sum())
print("PARQUET TOTAL COST:", parquet_result["cost"].sum())

con.close()
