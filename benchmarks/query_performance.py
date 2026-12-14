
import duckdb
import time
import platform

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

CSV_PATH = PROJECT_ROOT / "data" / "csv" / "cloud_costs.csv"
PARQUET_PATH = PROJECT_ROOT / "data" / "parquet" / "cloud_costs.parquet"

con = duckdb.connect()

csv_query = f"""
    SELECT SUM(cost)
    FROM read_csv_auto('{CSV_PATH.as_posix()}')
"""

parquet_query = f"""
    SELECT SUM(cost)
    FROM read_parquet('{PARQUET_PATH.as_posix()}')
"""


def benchmark(query, name):
    con.execute(query).fetchone()

    execution_times = []

    for i in range(10):
        start = time.perf_counter()
        result = con.execute(query).fetchone()
        end = time.perf_counter()

        execution_times.append(end - start)

    average_time = sum(execution_times) / len(execution_times)

    print("\n", name)
    print("Query Result:", result[0])
    print("Average Execution Time:", round(average_time, 6), "seconds")

    return average_time


print("FINOPSFLOW QUERY PERFORMANCE BENCHMARK")
print("---------------------------------------")
print("DuckDB Version:", duckdb.__version__)
print("Python Version:", platform.python_version())
print("Operating System:", platform.system())
print("Processor:", platform.processor())

row_count = con.execute(
    f"SELECT COUNT(*) FROM read_csv_auto('{CSV_PATH.as_posix()}')"
).fetchone()[0]

print("Number of Records:", row_count)
print("Warm-up Runs: 1")
print("Benchmark Runs: 10")

csv_time = benchmark(csv_query, "CSV PERFORMANCE")
parquet_time = benchmark(parquet_query, "PARQUET PERFORMANCE")

print("\nBENCHMARK COMPARISON")
print("---------------------------------------")
print("CSV Average Time:", round(csv_time, 6), "seconds")
print("Parquet Average Time:", round(parquet_time, 6), "seconds")

con.close()
