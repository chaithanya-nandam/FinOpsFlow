\# FinOpsFlow - AWS Dataset Research



\## Project Information

\- Project: FinOpsFlow

\- Member: Member 1 - AWS Billing Ingestion

\- Task: AWS Billing Ingestion

\- Dataset Type: AWS Cost and Usage Report (CUR)



\## 1. Dataset Source

Source: AWS Cost and Usage Report documentation



Official documentation:

https://docs.aws.amazon.com/cur/latest/userguide/what-is-cur.html



Sample CSV Dataset: Pending



\## 2. File Information

\- File Format: CSV

\- File Name: Pending

\- File Size: Pending

\- Total Rows: Pending

\- Total Columns: Pending



\## 3. Important AWS CUR Columns



| Column Name | Description |

|---|---|

| lineItem/UsageStartDate | Usage start date |

| lineItem/UsageEndDate | Usage end date |

| lineItem/ProductCode | AWS service name |

| lineItem/UsageAccountId | AWS account identifier |

| lineItem/UsageAmount | Usage quantity |

| lineItem/UnblendedCost | Usage cost |

| lineItem/CurrencyCode | Currency |



\## 4. Data Inspection

\- CSV delimiter: Pending

\- Header information: Pending

\- Date format: Pending

\- Cost format: Pending

\- Missing values: Pending

\- Duplicate records: Pending



\## 5. Current Status

AWS CUR format research started.

Sample dataset is not yet available.

Actual CSV inspection will be completed after obtaining an approved sample dataset.



\## 6. Conclusion

This document records the initial research for the AWS Billing Ingestion task. The dataset structure and data quality will be inspected once the sample CSV is available.


## Day 2 - AWS Billing Ingestion

### Implementation Status

Created the reusable Python ingestion module:

backend/ingestion/aws_ingestion.py

### Features Implemented

- Reads AWS billing CSV files.
- Automatically detects common CSV delimiters.
- Reads CSV headers and records.
- Checks for required columns.
- Reports file size and row count.
- Includes basic logging and error handling.

### Test Results

Test file: synthetic_aws_cur_sample.csv

Total data rows: 5
Total columns: 7

Status: Successful

### Dataset Limitation

The test dataset is synthetic and was created
only for testing the ingestion module.

An original AWS Cost and Usage Report (CUR)
dataset has not yet been obtained.

Actual AWS CUR validation is pending.