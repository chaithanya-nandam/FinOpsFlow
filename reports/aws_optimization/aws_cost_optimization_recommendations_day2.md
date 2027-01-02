# AWS Cost Optimization Recommendations - Week 4 Day 2

## Dataset Summary

- Total records: 91267
- Total Billed Cost: 408.375992 USD
- Total Effective Cost: 539.849967 USD
- Recommendations generated: 10

## Rule-Based Recommendations

| Category              | ServiceName                  | ResourceId          |   BilledCost |   EffectiveCost | Recommendation                                                                                                 | Priority   |
|:----------------------|:-----------------------------|:--------------------|-------------:|----------------:|:---------------------------------------------------------------------------------------------------------------|:-----------|
| High-Cost Service     | Amazon Elastic Compute Cloud | N/A                 |     364.692  |        496.165  | Review service usage, billing details, and available cost optimization options.                                | High       |
| High-Cost Resource    | Amazon Elastic Compute Cloud | i-09676b3839354c8ae |       0      |        111.469  | Review resource configuration, instance type, workload demand, and utilization before considering any changes. | High       |
| High-Cost Resource    | Amazon Elastic Compute Cloud | i-011dcab7fe91424d6 |      69.0432 |         69.0432 | Review resource configuration, instance type, workload demand, and utilization before considering any changes. | High       |
| High-Cost Resource    | Amazon Elastic Compute Cloud | i-08607d9bc435cb38f |      68.8692 |         68.9753 | Review resource configuration, instance type, workload demand, and utilization before considering any changes. | High       |
| High-Cost Resource    | Amazon Elastic Compute Cloud | i-02d3229d6696ee169 |       4.4892 |         43.8416 | Review resource configuration, instance type, workload demand, and utilization before considering any changes. | High       |
| High-Cost Service     | Amazon QuickSight            | N/A                 |      40.5806 |         40.5806 | Review service usage, billing details, and available cost optimization options.                                | High       |
| High-Cost Resource    | Amazon Elastic Compute Cloud | i-0cb7906f6529b583f |       0      |         38.2837 | Review resource configuration, instance type, workload demand, and utilization before considering any changes. | High       |
| High-Cost Resource    | Amazon Elastic Compute Cloud | i-0f6a57f12c94805ff |       0      |         38.2837 | Review resource configuration, instance type, workload demand, and utilization before considering any changes. | High       |
| Commitment Allocation | Multiple                     | Multiple            |       0      |        230.896  | Review Reserved Instance usage and allocation. Check commitment utilization and suitability.                   | Medium     |
| Spot Usage            | Amazon EC2                   | Multiple            |      25.685  |         25.685  | Review whether Spot workloads are suitable for interruption-tolerant applications.                             | Medium     |

## Limitations

- Recommendations are generated using predefined cost rules.
- High cost does not automatically mean waste.
- Utilization and workload requirements are not available.
- No resources are automatically modified or stopped.
- Savings amounts are not estimated without sufficient evidence.
- The input is a historical public AWS CUR sample, not a live account.

## Result

Rule-based AWS cost optimization recommendations generated successfully.
