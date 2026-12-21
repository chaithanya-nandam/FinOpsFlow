
from pathlib import Path
from decimal import Decimal
from collections import Counter, defaultdict
import re
import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[2]

SOURCE = ROOT / "data" / "processed" / "aws" / "aws_cur_processed.parquet"
NORMALIZED = ROOT / "data" / "processed" / "aws" / "aws_cur_focus.parquet"
REPORT = ROOT / "reports" / "aws_validation_report.md"

EXPECTED_BILLED = Decimal("408.3759924354")
EXPECTED_EFFECTIVE = Decimal("539.8499667354")

REQUIRED_COLUMNS = [
    "BillingAccountId",
    "BillingCurrency",
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargeCategory",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "BilledCost",
    "EffectiveCost",
    "Provider",
    "ServiceName",
    "SubAccountId",
]


def cost_value(value):
    if value is None:
        return Decimal("0")
    return Decimal(str(value))


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(f"Source file missing: {SOURCE}")

    if not NORMALIZED.exists():
        raise FileNotFoundError(f"Normalized file missing: {NORMALIZED}")

    source_table = pq.read_table(SOURCE)
    table = pq.read_table(NORMALIZED)

    rows = table.to_pylist()
    source_rows = source_table.to_pylist()
    columns = table.column_names

    checks = []
    errors = []

    def record(name, passed, details):
        checks.append((name, passed, details))
        if not passed:
            errors.append(name)

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in columns
    ]

    record(
        "Required columns",
        not missing_columns,
        f"Missing columns: {missing_columns}"
    )

    missing_values = {}

    for column in REQUIRED_COLUMNS:
        if column in columns:
            count = sum(
                row.get(column) is None
                or str(row.get(column)).strip() == ""
                for row in rows
            )
            missing_values[column] = count

    missing_required = sum(missing_values.values())

    record(
        "Required field missing values",
        missing_required == 0,
        f"Total missing values: {missing_required}"
    )

    source_columns = source_table.column_names

    source_counts = Counter(
        tuple(row.get(column) for column in source_columns)
        for row in source_rows
    )

    source_duplicate_rows = sum(
        count - 1 for count in source_counts.values()
        if count > 1
    )

    normalized_counts = Counter(
        tuple(row.get(column) for column in columns)
        for row in rows
    )

    normalized_duplicate_rows = sum(
        count - 1 for count in normalized_counts.values()
        if count > 1
    )

    record(
        "Source exact duplicate records",
        source_duplicate_rows == 0,
        f"Source duplicate rows: {source_duplicate_rows}; "
        f"identical normalized projections: {normalized_duplicate_rows}"
    )

    invalid_currencies = sum(
        not isinstance(row.get("BillingCurrency"), str)
        or re.fullmatch(
            r"[A-Z]{3}", row.get("BillingCurrency", "")
        ) is None
        for row in rows
    )

    record(
        "Currency format",
        invalid_currencies == 0,
        f"Invalid currency values: {invalid_currencies}"
    )

    currencies = sorted({
        row["BillingCurrency"]
        for row in rows
        if row.get("BillingCurrency")
    })

    record(
        "Currency consistency",
        len(currencies) == 1,
        f"Observed currencies: {currencies}"
    )

    invalid_dates = 0
    reversed_periods = 0

    for row in rows:
        start = row.get("ChargePeriodStart")
        end = row.get("ChargePeriodEnd")

        if start is None or end is None:
            invalid_dates += 1
        elif start > end:
            reversed_periods += 1

    record(
        "Charge period dates",
        invalid_dates == 0 and reversed_periods == 0,
        f"Missing dates: {invalid_dates}; "
        f"reversed periods: {reversed_periods}"
    )

    missing_billed = sum(
        row.get("BilledCost") is None for row in rows
    )

    missing_effective = sum(
        row.get("EffectiveCost") is None for row in rows
    )

    record(
        "Cost values",
        missing_billed == 0 and missing_effective == 0,
        f"Missing BilledCost: {missing_billed}; "
        f"Missing EffectiveCost: {missing_effective}"
    )

    billed_total = sum(
        (cost_value(row.get("BilledCost")) for row in rows),
        Decimal("0")
    )

    effective_total = sum(
        (cost_value(row.get("EffectiveCost")) for row in rows),
        Decimal("0")
    )

    source_billed_total = sum(
        (
            cost_value(row.get("line_item_unblended_cost"))
            for row in source_rows
        ),
        Decimal("0")
    )

    record(
        "BilledCost reconciliation",
        billed_total == source_billed_total
        and billed_total == EXPECTED_BILLED,
        f"Normalized: {billed_total}; "
        f"Source: {source_billed_total}; "
        f"Expected: {EXPECTED_BILLED}"
    )

    record(
        "EffectiveCost reconciliation",
        effective_total == EXPECTED_EFFECTIVE,
        f"Actual: {effective_total}; "
        f"Expected: {EXPECTED_EFFECTIVE}"
    )

    negative_billed = sum(
        cost_value(row.get("BilledCost")) < 0 for row in rows
    )

    negative_effective = sum(
        cost_value(row.get("EffectiveCost")) < 0 for row in rows
    )

    account_totals = defaultdict(lambda: Decimal("0"))
    service_totals = defaultdict(lambda: Decimal("0"))

    for row in rows:
        account = row.get("SubAccountId") or "Unknown"
        service = row.get("ServiceName") or "Unknown"

        account_totals[account] += cost_value(
            row.get("BilledCost")
        )

        service_totals[service] += cost_value(
            row.get("BilledCost")
        )

    account_total = sum(account_totals.values(), Decimal("0"))
    service_total = sum(service_totals.values(), Decimal("0"))

    record(
        "Account-level cost reconciliation",
        account_total == billed_total,
        f"Accounts: {len(account_totals)}; Total: {account_total}"
    )

    record(
        "Service-level cost reconciliation",
        service_total == billed_total,
        f"Services: {len(service_totals)}; Total: {service_total}"
    )

    report_lines = [
        "# AWS FOCUS Validation Report",
        "",
        "## Dataset Summary",
        f"- Source rows: {len(source_rows)}",
        f"- Normalized rows: {len(rows)}",
        f"- Normalized columns: {len(columns)}",
        "",
        "## Validation Results",
    ]

    for name, passed, details in checks:
        status = "PASSED" if passed else "FAILED"
        report_lines.append(f"- {name}: {status} – {details}")

    report_lines.extend([
        "",
        "## Cost Summary",
        f"- Source BilledCost: {source_billed_total}",
        f"- Normalized BilledCost: {billed_total}",
        f"- Normalized EffectiveCost: {effective_total}",
        f"- Expected EffectiveCost: {EXPECTED_EFFECTIVE}",
        f"- Negative BilledCost rows: {negative_billed}",
        f"- Negative EffectiveCost rows: {negative_effective}",
        "",
        "## Duplicate Analysis",
        f"- Exact duplicates in source: {source_duplicate_rows}",
        f"- Identical normalized projections: {normalized_duplicate_rows}",
        "- Normalized projections are not automatically treated as source duplicates.",
        "",
        "## Account-Level Costs",
    ])

    for account, total in sorted(account_totals.items()):
        report_lines.append(f"- {account}: {total}")

    report_lines.extend([
        "",
        "## Service-Level Costs",
    ])

    for service, total in sorted(service_totals.items()):
        report_lines.append(f"- {service}: {total}")

    report_lines.extend([
        "",
        "## Overall Status",
        f"- Passed checks: {len(checks) - len(errors)}",
        f"- Failed checks: {len(errors)}",
        f"- Result: {'PASSED' if not errors else 'FAILED'}",
        "",
        "## Notes",
        "- Negative costs are reported separately, not automatically rejected.",
        "- Duplicate validation compares complete original AWS source records.",
        "- Different source records can become identical after normalization.",
        "- Account and service totals are reconciled against BilledCost.",
        "- This validation does not establish strict FOCUS 1.0 compliance.",
    ])

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(report_lines), encoding="utf-8")

    print("AWS FOCUS VALIDATION")
    print("=" * 45)

    for name, passed, details in checks:
        print(f"{'PASSED' if passed else 'FAILED'}: {name}")
        print(details)

    print("\nCOST SUMMARY")
    print("BilledCost:", billed_total)
    print("EffectiveCost:", effective_total)
    print("Negative BilledCost rows:", negative_billed)
    print("Negative EffectiveCost rows:", negative_effective)

    print("\nDUPLICATE ANALYSIS")
    print("Source exact duplicates:", source_duplicate_rows)
    print("Normalized duplicate projections:", normalized_duplicate_rows)

    print("\nAccount groups:", len(account_totals))
    print("Service groups:", len(service_totals))

    print("\nPassed checks:", len(checks) - len(errors))
    print("Failed checks:", len(errors))
    print("Overall:", "PASSED" if not errors else "FAILED")
    print("Report:", REPORT)


if __name__ == "__main__":
    main()
