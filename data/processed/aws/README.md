
# FinOpsFlow – Cloud Cost Intelligence & Unit Economics Engine

## Project Overview

FinOpsFlow is a cloud cost intelligence project designed to process cloud billing data and support cloud cost analysis.

This module focuses on AWS Billing Ingestion. It reads AWS Cost and Usage Report (CUR) data, validates records, identifies invalid and duplicate entries, and generates compressed Parquet output.

## AWS Billing Ingestion

### Dataset Information

- Source: AWS Well-Architected Labs public sample
- File: aws_cur_dataset.csv
- Format: CSV
- Original size: Approximately 101.39 MB
- Total records: 91,264
- Total columns: 127

Note: This is a historical public AWS CUR sample, not live billing data from a personal AWS account.

### Required Columns

- line_item_usage_start_date
- line_item_usage_end_date
- line_item_product_code
- line_item_usage_account_id
- line_item_usage_amount
- line_item_unblended_cost
- line_item_currency_code

## Project Structure

```text
FinOpsFlow/
│
├── backend/
│   └── ingestion/
│       └── aws_ingestion.py
│
├── data/
│   ├── raw/
│   │   └── aws/
│   │       ├── synthetic_aws_cur_sample.csv
│   │       └── aws_cur_dataset.csv
│   │
│   └── processed/
│       └── aws/
│           ├── aws_cur_processed.parquet
│           └── README.md
│
├── reports/
│   ├── aws_dataset_note.md
│   ├── aws_rejected_records.jsonl
│   └── aws_validation_report.md
│
├── inspect_aws_csv.py
├── README.md
└── .gitignore
```

## Technologies Used

- Python
- CSV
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

Run the following command from the project root directory:

```bash
python backend/ingestion/aws_ingestion.py
```

The pipeline performs:

1. Reads the AWS CUR CSV file.
2. Checks required columns.
3. Validates dates and numeric values.
4. Detects blank required values and malformed rows.
5. Identifies exact duplicate records.
6. Processes records in batches of 1,000.
7. Generates Parquet output using Snappy compression.
8. Creates a rejected-record report.
9. Reads the Parquet output back for verification.
10. Compares row counts and cost totals.

## Output Locations

Processed Parquet file:

`data/processed/aws/aws_cur_processed.parquet`

Rejected records report:

`reports/aws_rejected_records.jsonl`

Validation report:

`reports/aws_validation_report.md`

Dataset documentation:

`reports/aws_dataset_note.md`

## Validation Results

| Metric | Result |
|---|---:|
| Total records | 91,264 |
| Valid records | 91,264 |
| Invalid records | 0 |
| Duplicate records | 0 |
| Required column nulls | 0 |
| Parquet columns | 127 |
| CSV cost total | 408.3759924354 |
| Parquet cost total | 408.3759924354 |
| Parquet size | 5.35 MB |

Read-back verification: PASSED

## Important Notes

- The original AWS CUR CSV file is preserved.
- Large raw CSV and generated Parquet files are excluded from Git.
- The dataset is a historical public sample.
- Financial values are processed using Python Decimal to preserve precision.
- Rejected records are documented in a JSON Lines report.

## Module Status

AWS Billing Ingestion – Week 1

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
