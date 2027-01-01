# AWS Cost Optimization Analysis - Week 4 Day 1

## Dataset Summary
- Input file: aws_cur_focus.parquet
- Total records: 91267
- Billing currencies: USD
- Total Billed Cost: 408.375992
- Total Effective Cost: 539.849967

## High-Cost Services

| ServiceName                        |   BilledCost |   EffectiveCost |   RecordCount |
|:-----------------------------------|-------------:|----------------:|--------------:|
| Amazon Elastic Compute Cloud       |   364.692    |      496.165    |         39353 |
| Amazon QuickSight                  |    40.5806   |       40.5806   |          2004 |
| AWS Config                         |     2.111    |        2.111    |             8 |
| Amazon GuardDuty                   |     0.493463 |        0.493463 |          8793 |
| Amazon Simple Storage Service      |     0.27132  |        0.27132  |         33672 |
| Amazon Relational Database Service |     0.224512 |        0.224512 |            31 |
| Amazon Athena                      |     0.00295  |        0.00295  |             5 |
| CloudWatch Events                  |     0.000577 |        0.000577 |           283 |
| Amazon Glacier                     |     0        |        0        |            15 |
| AWS Key Management Service         |     0        |        0        |            32 |

## Top 10 Resources by Effective Cost

| ServiceName                  | ResourceId          |   BilledCost |   EffectiveCost |   RecordCount |
|:-----------------------------|:--------------------|-------------:|----------------:|--------------:|
| Amazon Elastic Compute Cloud | i-09676b3839354c8ae |      0       |       111.469   |          1484 |
| Amazon Elastic Compute Cloud | i-011dcab7fe91424d6 |     69.0432  |        69.0432  |          2412 |
| Amazon Elastic Compute Cloud | i-08607d9bc435cb38f |     68.8692  |        68.9753  |          2632 |
| Amazon Elastic Compute Cloud | i-02d3229d6696ee169 |      4.4892  |        43.8416  |          6112 |
| Amazon Elastic Compute Cloud | i-0f6a57f12c94805ff |      0       |        38.2837  |          1488 |
| Amazon Elastic Compute Cloud | i-0cb7906f6529b583f |      0       |        38.2837  |          1488 |
| Amazon Elastic Compute Cloud | i-0f837d123891f5b20 |     14.2591  |        14.2591  |           417 |
| Amazon Elastic Compute Cloud | i-0f6011f7fc36d46ee |      8.6072  |         8.6072  |           744 |
| Amazon Elastic Compute Cloud | i-08bff6386ffeb0d8e |      8.28933 |         8.28933 |           253 |
| Amazon Elastic Compute Cloud | i-02857bb116e75673a |      7.79588 |         7.79588 |          1806 |

## Resource Cost Coverage
- Billed cost across identified resources: 211.929742
- Effective cost across identified resources: 442.825273
- Resource costs do not represent the full dataset total because some charges have no ResourceId.

## Initial Optimization Investigation Areas
1. Review high-cost EC2 instances and their instance types.
2. Investigate whether On-Demand workloads are suitable for Savings Plans or Reserved Instances.
3. Review Spot usage and workload suitability.
4. Examine resources with high EffectiveCost even when BilledCost is zero, as these may include commitment allocations.
5. Investigate service-level costs and resource usage before proposing changes.

## Limitations
- This is a historical public AWS CUR sample, not a live AWS account.
- The dataset does not establish current resource status or utilization.
- Cost analysis alone cannot confirm that a resource is idle or safe to stop.
- Recommendations require workload, usage, and operational validation.

## Result
AWS service-wise and resource-wise cost analysis completed successfully.
