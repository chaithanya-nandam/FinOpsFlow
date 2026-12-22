
import duckdb
import time
import os

database_path = "data/finops.duckdb"
benchmark_file = "data/benchmark_10m.parquet"

con = duckdb.connect(database_path)

print("DUCKDB 10 MILLION ROW PERFORMANCE BENCHMARK")
print("-------------------------------------------")

print("\nGenerating 10 million synthetic cloud cost records...")

start = time.time()

con.execute("""
CREATE OR REPLACE TABLE benchmark_10m AS
SELECT
    i AS record_id,
    CASE
        WHEN i % 2 = 0 THEN 'AWS'
        ELSE 'Azure'
    END AS provider,
    'Service_' || (i % 20) AS service_name,
    DATE '2026-01-01' + CAST(i % 365 AS INTEGER) AS usage_date,
    ROUND((i % 1000) * 0.15, 2) AS cost
FROM range(10000000) AS t(i)
""")

generation_time = time.time() - start

print("Records generated:", con.execute(
    "SELECT COUNT(*) FROM benchmark_10m"
).fetchone()[0])

print("Generation time:", round(generation_time, 2), "seconds")

print("\nRunning analytical aggregation query...")

query = """
SELECT
    provider,
    service_name,
    COUNT(*) AS records,
    ROUND(SUM(cost), 2) AS total_cost
FROM benchmark_10m
GROUP BY provider, service_name
ORDER BY provider, service_name
"""

start = time.time()
result = con.execute(query).df()
query_time = time.time() - start

print(result.to_string(index=False))
print("\nQuery execution time:", round(query_time, 4), "seconds")

print("\nExporting data to Parquet...")

start = time.time()

con.execute(f"""
COPY benchmark_10m
TO '{benchmark_file}'
(FORMAT PARQUET)
""")

parquet_time = time.time() - start

print("Parquet export time:", round(parquet_time, 2), "seconds")
print("Parquet file size:", round(os.path.getsize(benchmark_file) / (1024 * 1024), 2), "MB")

con.close()

print("\n10 MILLION ROW BENCHMARK COMPLETED")
