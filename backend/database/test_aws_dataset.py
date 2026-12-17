
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = PROJECT_ROOT / "data" / "raw" / "aws" / "synthetic_aws_cur_sample.csv"

con = duckdb.connect()

print("AWS DATASET INSPECTION")

result = con.execute(f"""
    DESCRIBE
    SELECT * FROM read_csv_auto('{CSV_PATH.as_posix()}')
""").fetchdf()

print("\nAWS DATASET SCHEMA")
print(result)

data = con.execute(f"""
    SELECT * FROM read_csv_auto('{CSV_PATH.as_posix()}')
""").fetchdf()

print("\nFIRST FIVE RECORDS")
print(data.head())

print("\nTOTAL RECORDS")
print(len(data))

print("\nTOTAL AWS COST")
total = con.execute(f"""
    SELECT SUM(line_item_unblended_cost)
    FROM read_csv_auto('{CSV_PATH.as_posix()}')
""").fetchone()[0]

print(total)

con.close()
