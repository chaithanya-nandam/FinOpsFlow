
# Day 6 – AWS and Azure Dataset Integration

## Objective
To inspect AWS and Azure cloud billing datasets, load them into DuckDB, and perform cost aggregations.

## 1. AWS Dataset Integration

Source branch: Sahithi

Dataset: synthetic_aws_cur_sample.csv

Total records: 5
Total columns: 7
Total AWS cost: 14.00 USD

AWS cost by service:
- AmazonEC2: 7.00 USD
- AmazonRDS: 3.75 USD
- AmazonS3: 3.25 USD

DuckDB table created: aws_costs

## 2. Azure Dataset Integration

Source branch: chaithanya

Dataset: EA-Cost-Actual.csv

Total records: 135,253
Total columns: 55
Currency: USD
Total Azure cost: 35,445.85903 USD

Top Azure services:
- Microsoft Fabric: 20,730.480879 USD
- Microsoft SQL: 4,576.321277 USD
- Microsoft Compute: 3,938.949802 USD
- Microsoft Web: 1,918.446073 USD
- Microsoft Data Factory: 1,034.392507 USD

DuckDB table created: azure_costs

## 3. Database Verification

Database: data/finops.duckdb

Verified tables:
- cloud_costs
- aws_costs
- azure_costs

AWS records verified: 5
Azure records verified: 135,253

## 4. Scripts Created

- backend/database/test_aws_dataset.py
- backend/database/load_aws_dataset.py
- backend/database/test_azure_dataset.py
- backend/database/load_azure_dataset.py

## 5. Conclusion

Successfully inspected and loaded AWS and Azure billing datasets into DuckDB.

Performed service-wise cost aggregations and verified record counts for both cloud providers.

The database is ready for further cloud cost analytics.
