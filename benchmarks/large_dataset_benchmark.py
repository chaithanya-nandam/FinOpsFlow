
import duckdb
import time
import platform
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

CSV_PATH = PROJECT_ROOT / "data" / "csv" / "cloud_costs_large.csv"
PARQUET_PATH = PROJECT_ROOT / "data" / "parquet" / "cloud_costs_large.parquet"

con = duckdb.connect()

csv_query = f"""
    SELECT cloud_provider, SUM(cost) AS total_cost
    FROM read_csv_auto('{CSV_PATH.as_posix()}')
    GROUP BY cloud_provider
"""

parquet_query = f"""
    SELECT cloud_provider, SUM(cost) AS total_cost
    FROM read_parquet('{PARQUET_PATH.as_posix()}')
    GROUP BY cloud_provider
"""


def benchmark(query, name):
    con.execute(query).fetchall()

    times = []

    for _ in range(10):
        start = time.perf_counter()
        result = con.execute(query).fetchall()
        end = time.perf_counter()

        times.append(end - start)

    average_time = sum(times) / len(times)

    print("\n" + name)
    print("Query Results:", result)
    print("Average Execution Time:", round(average_time, 6), "seconds")
    print("Minimum Execution Time:", round(min(times), 6), "seconds")
    print("Maximum Execution Time:", round(max(times), 6), "seconds")

    return average_time


print("FINOPSFLOW LARGE DATASET BENCHMARK")
print("---------------------------------------")
print("DuckDB Version:", duckdb.__version__)
print("Python Version:", platform.python_version())
print("Operating System:", platform.system())
print("Processor:", platform.processor())

row_count = con.execute(
    f"SELECT COUNT(*) FROM read_csv_auto('{CSV_PATH.as_posix()}')"
).fetchone()[0]

print("Number of Records:", row_count)
print("Warm-up Runs: 1 per format")
print("Benchmark Runs: 10 per format")

csv_time = benchmark(csv_query, "CSV PERFORMANCE")
parquet_time = benchmark(parquet_query, "PARQUET PERFORMANCE")

print("\nBENCHMARK COMPARISON")
print("---------------------------------------")
print("CSV Average:", round(csv_time, 6), "seconds")
print("Parquet Average:", round(parquet_time, 6), "seconds")

if parquet_time > 0:
    print("Parquet Speedup:", round(csv_time / parquet_time, 2), "times")

con.close()
