# FinOpsFlow – Day 5 Benchmark Report

## 1. Objective

To evaluate CSV and Parquet query performance using a larger synthetic cloud cost dataset with DuckDB.

## 2. Dataset Details

- Dataset: Cloud Cost Records
- Number of records: 100,000
- Cloud providers: AWS, Azure, GCP
- Data type: Synthetic data
- CSV file: `data/csv/cloud_costs_large.csv`
- Parquet file: `data/parquet/cloud_costs_large.parquet`

## 3. Environment Details

- DuckDB Version: 2.0.1
- Python Version: 3.13.3
- Operating System: Windows
- Processor: Intel64 Family 6 Model 154 Stepping 4, GenuineIntel
- Warm-up runs: 1 per format
- Benchmark runs: 10 per format

## 4. Benchmark Query

The benchmark calculates the total cloud cost grouped by cloud provider.

## 5. Performance Results

| Metric | CSV | Parquet |
|---|---:|---:|
| Average execution time | 0.054442 sec | 0.004524 sec |
| Minimum execution time | 0.049552 sec | 0.003385 sec |
| Maximum execution time | 0.061677 sec | 0.006280 sec |

## 6. Cloud Provider-wise Results

| Provider | Total Cost |
|---|---:|
| AWS | 8382771.59 |
| Azure | 8434737.35 |
| GCP | 8384838.80 |

Both formats returned matching provider-wise totals.

## 7. Performance Analysis

Parquet completed the aggregation query approximately 12.03 times faster than CSV in this benchmark.

This indicates that Parquet can provide better query performance for analytical workloads.

The result is specific to this machine, dataset, and query. Additional tests with different dataset sizes and query types would provide a broader comparison.

## 8. Deliverables

- `backend/database/generate_large_dataset.py`
- `backend/database/convert_large_to_parquet.py`
- `benchmarks/large_dataset_benchmark.py`
- `data/csv/cloud_costs_large.csv`
- `data/parquet/cloud_costs_large.parquet`
- `docs/day5_benchmark_report.md`

## 9. Conclusion

Successfully generated 100,000 synthetic cloud cost records, converted the CSV dataset into Parquet, and performed repeatable performance benchmarking using DuckDB.

Parquet demonstrated approximately 12.03 times faster average execution for the tested aggregation query.

**Day 5 benchmark testing completed.**