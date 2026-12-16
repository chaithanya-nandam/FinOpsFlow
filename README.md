# FinOpsFlow – Cloud Cost Intelligence & Unit Economics Engine

## Project Overview

FinOpsFlow is a cloud cost intelligence project designed to process cloud billing data and support cloud cost analysis.

This module focuses on AWS Billing Ingestion. It reads AWS Cost and Usage Report (CUR) data, validates records, identifies invalid and duplicate entries, and generates compressed Parquet output.

## AWS Billing Ingestion

### Dataset Information

- Source: AWS Well-Architected Labs public sample
- File: `aws_cur_dataset.csv`
- Format: CSV
- Original size: Approximately 101.39 MB
- Total records: 91,264
- Total columns: 127

Note: This is a historical public AWS CUR sample, not live billing data from a personal AWS account.

### Required Columns

- `line_item_usage_start_date`
- `line_item_usage_end_date`
- `line_item_product_code`
- `line_item_usage_account_id`
- `line_item_usage_amount`
- `line_item_unblended_cost`
- `line_item_currency_code`

## Technologies Used

- Python
- PyArrow
- Apache Parquet
- SQLite
- Decimal
- Python Logging
- Git and GitHub

## Installation

Install the required dependency:

```bash
python -m pip install pyarrow
```

## Running the AWS Ingestion Pipeline

Place the downloaded and extracted CSV file at:

`data/raw/aws/aws_cur_dataset.csv`

Run from the project root:

```bash
python backend/ingestion/aws_ingestion.py
```

The pipeline validates the selected fields, detects exact duplicate rows, processes records in batches of 1,000, writes Parquet output using Snappy compression, and verifies the output.

## Output Locations

- Parquet: `data/processed/aws/aws_cur_processed.parquet`
- Rejected records: `reports/aws_rejected_records.jsonl`
- Validation report: `reports/aws_validation_report.md`
- Dataset note: `reports/aws_dataset_note.md`

## Validation Results

| Metric | Result |
|---|---:|
| Total records | 91,264 |
| Valid records | 91,264 |
| Invalid records | 0 |
| Duplicate records | 0 |
| Required column nulls | 0 |
| Parquet columns | 127 |
| CSV unblended cost total | 408.3759924354 |
| Parquet unblended cost total | 408.3759924354 |
| Parquet size | 5.35 MB |

**Read-back verification: PASSED**

## Important Notes

- The original AWS CUR CSV file is preserved.
- The large raw CSV and generated Parquet output are excluded from Git.
- The sample is historical public data.
- Financial values are processed using Python `Decimal`.
- All 127 columns are preserved as strings in the Parquet output; selected date and numeric fields are validated.
- Rejected records are written to a JSON Lines report.

## Module Status

- Day 1: AWS CUR research and inspection – Completed
- Day 2: CSV ingestion – Completed
- Day 3: Validation and error handling – Completed
- Day 4: Parquet generation and verification – Completed
- Day 5: Validation and cost reconciliation – Completed
- Day 6: Logging and documentation – Completed
- Day 7: DuckDB compatibility testing – Completed
Note: Shared schema and analytics compatibility were tested successfully
using a temporary DuckDB table. Loading into the shared persistent
finops.duckdb database remains pending.