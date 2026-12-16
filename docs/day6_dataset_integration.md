# Day 6 – AWS and Azure Dataset Integration

## Objective
To inspect cloud billing datasets from AWS and Azure and prepare them for integration with DuckDB.

## 1. AWS Dataset Inspection

Source branch: `Sahithi`

Dataset: `synthetic_aws_cur_sample.csv`

Inspected fields:
- line_item_usage_start_date
- line_item_usage_end_date
- line_item_product_code
- line_item_usage_account_id
- line_item_usage_amount
- line_item_unblended_cost
- line_item_currency_code

The dataset follows an AWS Cost and Usage Report (CUR)-like structure.

## 2. Azure Dataset Investigation

Source branch: `chaithanya`

Expected dataset: `EA-Cost-Actual.csv`

The shared file was identified as a Git LFS pointer rather than the actual CSV dataset.

Expected actual file size: 141,330,529 bytes.

The actual dataset download and schema inspection are pending.

## 3. DuckDB Integration Plan

1. Retrieve the actual Azure billing CSV.
2. Inspect AWS and Azure column names and data types.
3. Load both datasets using DuckDB.
4. Perform cloud-provider-wise and service-wise cost aggregations.
5. Document dataset differences and validation results.

## 4. Current Progress

- AWS dataset structure inspected.
- Azure dataset location investigated.
- Git LFS pointer issue identified.
- DuckDB integration plan prepared.

## 5. Next Steps

Complete Azure dataset retrieval, inspect its schema, and perform cloud billing analytics using DuckDB.