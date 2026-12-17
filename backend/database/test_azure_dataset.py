
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = PROJECT_ROOT / "data" / "raw" / "azure" / "EA-Cost-Actual.csv"

con = duckdb.connect()

print("AZURE DATASET INSPECTION")

print("\nAZURE DATASET SCHEMA")

schema = con.execute(f"""
    DESCRIBE
    SELECT * FROM read_csv_auto('{CSV_PATH.as_posix()}')
""").fetchdf()

print(schema)

print("\nFIRST FIVE RECORDS")

data = con.execute(f"""
    SELECT * FROM read_csv_auto('{CSV_PATH.as_posix()}')
    LIMIT 5
""").fetchdf()

print(data)

print("\nTOTAL RECORDS")

count = con.execute(f"""
    SELECT COUNT(*)
    FROM read_csv_auto('{CSV_PATH.as_posix()}')
""").fetchone()[0]

print(count)

con.close()
