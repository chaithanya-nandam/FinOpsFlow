# FinOpsFlow – Week 2 Final Report

## 1. Project Overview

**Project:** Cloud Cost Intelligence & Unit Economics Engine  
**Module:** DuckDB and dbt Data Engineering  
**Member:** Member 3

The objective was to integrate AWS and Azure normalized cloud cost datasets using DuckDB and dbt, build analytical models, perform data-quality validation, and benchmark query performance.

## 2. Dataset Integration

| Cloud Provider | Records | Total Billed Cost (USD) | Total Effective Cost (USD) |
|---|---:|---:|---:|
| AWS | 91,267 | 408.38 | 539.85 |
| Azure | 135,253 | 35,445.86 | 35,445.86 |
| **Total** | **226,520** | **35,854.24** | **35,985.71** |

Note: Azure EffectiveCost uses BilledCost as a documented proxy. It is not directly equivalent to AWS amortized effective cost.

## 3. dbt Analytical Models

Created and executed nine dbt models:

- AWS staging model
- Azure staging model
- Unified cloud cost model
- Daily cloud cost model
- Monthly cloud cost model
- Account-level cloud cost model
- Service-level cloud cost model
- Two default dbt example models

## 4. Data Quality Testing

Executed the complete dbt test suite.

| Test Metric | Result |
|---|---:|
| Total tests | 29 |
| Passed | 29 |
| Failed | 0 |
| Warnings | 0 |

All 29 data-quality tests passed successfully.

## 5. Documentation

Generated dbt documentation using `dbt docs generate`.

The catalog was generated successfully in the dbt target directory.

## 6. DuckDB 10-Million-Row Performance Benchmark

Generated 10 million synthetic cloud cost records using DuckDB.

| Benchmark Metric | Result |
|---|---:|
| Records generated | 10,000,000 |
| Data generation time | 4.02 seconds |
| Analytical aggregation time | 0.8051 seconds |
| Parquet export time | 0.63 seconds |
| Parquet file size | 58.14 MB |

The dataset contained two cloud providers, AWS and Azure, and 20 service categories.

DuckDB successfully performed provider-wise and service-wise cost aggregation.

## 7. Conclusion

Successfully integrated AWS and Azure normalized datasets into DuckDB, developed dbt staging and analytical models, and validated data quality with 29 passing tests.

The 10-million-row benchmark demonstrated DuckDB's ability to generate, aggregate, and export a large synthetic cloud cost dataset efficiently.

The Week 2 work establishes the analytical database and transformation layer for the FinOpsFlow project.