
# AWS Billing Ingestion – Validation Report

## 1. Dataset Information

- **Dataset:** AWS Cost and Usage Report (CUR)
- **Source file:** Dec2018-WorkshopCUR-00001.csv
- **Source:** AWS Well-Architected Labs public sample
- **Format:** CSV
- **Processed format:** Parquet
- **Original file size:** 101.39 MB
- **Processed file size:** 5.35 MB
- **Total source records:** 91,264

## 2. Row Count Validation

| Metric | Count |
|---|---:|
| Total CSV rows | 91,264 |
| Valid rows | 91,264 |
| Invalid rows | 0 |
| Duplicate rows | 0 |
| Parquet rows | 91,264 |

**Result:** CSV and Parquet row counts match.

## 3. Required Column Validation

The following required columns were checked:

- line_item_usage_start_date
- line_item_usage_end_date
- line_item_product_code
- line_item_usage_account_id
- line_item_usage_amount
- line_item_unblended_cost
- line_item_currency_code

- Missing required columns: 0
- Required column null values in Parquet: 0

**Result:** All required columns are present.

## 4. Data Quality Validation

| Validation | Invalid Records |
|---|---:|
| Blank required values | 0 |
| Invalid dates | 0 |
| Invalid numeric values | 0 |
| Malformed rows | 0 |
| Exact duplicate rows | 0 |

**Result:** All 91,264 records passed the implemented validation checks.

## 5. Cost Reconciliation

- **CSV validated unblended cost total:** 408.3759924354
- **Parquet unblended cost total:** 408.3759924354
- **Difference:** 0

**Result:** Cost totals match exactly.

## 6. Parquet Verification

- Output file: data/processed/aws/aws_cur_processed.parquet
- Output format: Apache Parquet
- Compression: Snappy
- Batch size: 1,000 records
- Total rows read back: 91,264
- Total columns: 127
- Required column nulls: 0

**Read-back verification:** PASSED

## 7. Conclusion

The AWS CUR ingestion pipeline successfully processed the historical public AWS billing dataset.

All 91,264 records passed the implemented validation checks. The Parquet output was successfully generated and read back. Row counts and unblended cost totals matched the source validation results.

The original CSV file remains unchanged.

**Overall status: PASSED**
