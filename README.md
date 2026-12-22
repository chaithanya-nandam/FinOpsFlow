# FinOpsFlow – Cloud Cost Intelligence & Unit Economics Engine

## Project Overview

FinOpsFlow is a cloud cost intelligence project designed to process cloud billing data and support cloud cost analysis.

This module focuses on AWS Billing Ingestion, FOCUS-aligned normalization, data validation, and Parquet processing.

The pipeline reads AWS Cost and Usage Report (CUR) data, validates records, normalizes billing information into a FOCUS-oriented structure, and generates Parquet output.

## AWS Dataset Information

- Source: AWS Well-Architected Labs public sample
- File: `aws_cur_dataset.csv`
- Format: CSV
- Original size: Approximately 101.39 MB
- Total records: 91,264
- Total columns: 127

Note: This is a historical public AWS CUR sample, not live billing data from a personal AWS account.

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

## Project Structure

```text
FinOpsFlow/
├── backend/
│   ├── ingestion/
│   │   └── aws_ingestion.py
│   ├── normalization/
│   │   └── aws_normalization.py
│   └── validation/
│       ├── aws_validation.py
│       └── aws_focus_schema_test.py
├── data/
│   ├── raw/
│   │   └── aws/
│   └── processed/
│       └── aws/
├── reports/
│   ├── aws_dataset_note.md
│   ├── aws_rejected_records.jsonl
│   ├── aws_validation_report.md
│   ├── aws_focus_mapping.md
│   ├── aws_normalization_report.md
│   └── aws_focus_schema_test.md
└── README.md
```

## Week 1 – AWS Billing Ingestion

The ingestion pipeline:

1. Reads the AWS CUR CSV dataset.
2. Validates required columns and values.
3. Checks dates and numeric fields.
4. Identifies malformed and duplicate records.
5. Processes records in batches.
6. Generates Parquet output using Snappy compression.
7. Verifies the generated Parquet data.

### Run ingestion

Place the CSV file at:

`data/raw/aws/aws_cur_dataset.csv`

Run:

```bash
python backend/ingestion/aws_ingestion.py
```

### Ingestion Results

| Metric | Result |
|---|---:|
| Total records | 91,264 |
| Valid records | 91,264 |
| Invalid records | 0 |
| Duplicate records | 0 |
| Required column nulls | 0 |
| Parquet columns | 127 |
| Unblended cost total | 408.3759924354 |
| Parquet size | 5.35 MB |

**Read-back verification: PASSED**

## Week 2 – AWS FOCUS-Aligned Normalization

The AWS normalization module maps selected AWS CUR fields into a FOCUS-oriented structure.

Implemented operations:

1. Read processed AWS Parquet data.
2. Map AWS source columns to FOCUS-oriented columns.
3. Standardize billing and charge-period dates.
4. Process currency and financial values.
5. Calculate effective costs, including unused commitment costs.
6. Generate normalized Parquet output.

### Run normalization

```bash
python backend/normalization/aws_normalization.py
```

### Normalization Results

| Metric | Result |
|---|---:|
| Source rows | 91,264 |
| Unused commitment rows added | 3 |
| Normalized rows | 91,267 |
| Output columns | 28 |
| BilledCost total | 408.3759924354 |
| EffectiveCost total | 539.8499667354 |
| ListCost total | 580.76207306740 |
| Currency | USD |
| Missing BilledCost | 0 |
| Missing EffectiveCost | 0 |

EffectiveCost matched the expected reference total.

**Parquet read-back verification: PASSED**

## AWS Validation

The validation module checks:

- Required normalized columns.
- Missing required values.
- Exact duplicate source records.
- Currency format and consistency.
- Charge-period dates.
- Missing cost values.
- BilledCost reconciliation.
- EffectiveCost reconciliation.
- Account-level cost reconciliation.
- Service-level cost reconciliation.

Run:

```bash
python backend/validation/aws_validation.py
```

### Validation Results

| Metric | Result |
|---|---:|
| Passed checks | 11 |
| Failed checks | 0 |
| Source exact duplicates | 0 |
| Identical normalized projections | 373 |
| Account groups in validation | 2 subaccounts |
| Service groups | 16 |

**Overall AWS validation: PASSED**

The 373 identical normalized projections are not exact duplicate source records.

## FOCUS Schema Compatibility Testing

The schema compatibility test checks mandatory FOCUS columns, data types, ListCost null values, and account, subaccount, and service-level cost aggregation.

Run:

```bash
python backend/validation/aws_focus_schema_test.py
```

### Schema Test Results

| Check | Result |
|---|---|
| Parquet file exists | Passed |
| Mandatory FOCUS columns | Failed |
| Mandatory column data types | Passed |
| ListCost null check | Failed |
| Account-level aggregation | Passed |
| Subaccount-level aggregation | Passed |
| Service-level aggregation | Passed |

**Overall: PARTIAL / FAILED**

Known limitations:

- `BillingAccountName` and `ChargeClass` are not mapped.
- Three normalized records have null `ListCost`.
- `PricingUnit` has 19,439 null values, and its conditional validation remains unresolved because `ChargeClass` is missing.
- Some FOCUS fields use prototype mappings.
- Full FOCUS 1.0 conformance has not been established.

These limitations are documented rather than filled with unverified values.

## Output Locations

| Output | Location |
|---|---|
| Ingestion Parquet | `data/processed/aws/aws_cur_processed.parquet` |
| Normalized FOCUS Parquet | `data/processed/aws/aws_cur_focus.parquet` |
| Rejected records | `reports/aws_rejected_records.jsonl` |
| Dataset documentation | `reports/aws_dataset_note.md` |
| FOCUS mapping | `reports/aws_focus_mapping.md` |
| Normalization report | `reports/aws_normalization_report.md` |
| AWS validation report | `reports/aws_validation_report.md` |
| Schema compatibility report | `reports/aws_focus_schema_test.md` |

## Important Notes

- The original AWS CUR CSV is historical public sample data.
- Financial calculations use Python Decimal for precision.
- The ingestion output preserves the 127 source columns.
- The normalized output contains 28 FOCUS-oriented columns.
- The normalized output is a prototype and is not certified as fully FOCUS 1.0 compliant.
- Azure normalization and unified multi-cloud FOCUS integration are not included in this AWS module.

## Module Status

### Week 1

- Day 1: AWS CUR research and inspection – Completed
- Day 2: CSV ingestion – Completed
- Day 3: Validation and error handling – Completed
- Day 4: Parquet generation and verification – Completed
- Day 5: Validation and cost reconciliation – Completed
- Day 6: Logging and documentation – Completed
- Day 7: DuckDB compatibility testing – Completed

Note: DuckDB compatibility was tested using a temporary table. Loading into the shared persistent database remains pending.

### Week 2

- Day 1: FOCUS schema study and AWS mapping – Completed
- Day 2: AWS FOCUS-aligned normalization – Completed
- Day 3: AWS data validation – Completed
- Day 4: FOCUS schema compatibility testing – Completed with documented limitations
- Day 5: Complete pipeline execution, verification, and final documentation – Completed