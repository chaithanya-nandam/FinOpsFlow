

from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]

PARQUET = ROOT / "data" / "processed" / "aws" / "aws_cur_focus.parquet"
REPORT = ROOT / "reports" / "aws_focus_schema_test.md"

MANDATORY_COLUMNS = {
    "BilledCost": "decimal",
    "BillingAccountId": "string",
    "BillingAccountName": "string",
    "BillingCurrency": "string",
    "BillingPeriodEnd": "timestamp",
    "BillingPeriodStart": "timestamp",
    "ChargeCategory": "string",
    "ChargeClass": "string",
    "ChargeDescription": "string",
    "ChargePeriodEnd": "timestamp",
    "ChargePeriodStart": "timestamp",
    "EffectiveCost": "decimal",
    "InvoiceIssuer": "string",
    "ListCost": "decimal",
    "PricingQuantity": "decimal",
    "PricingUnit": "string",
    "Provider": "string",
    "Publisher": "string",
    "ServiceCategory": "string",
    "ServiceName": "string",
}


def matches_type(data_type, expected):
    if expected == "string":
        return pa.types.is_string(data_type)
    if expected == "timestamp":
        return pa.types.is_timestamp(data_type)
    if expected == "decimal":
        return pa.types.is_decimal(data_type)
    return False


def main():
    if not PARQUET.exists():
        raise FileNotFoundError(f"Normalized Parquet not found: {PARQUET}")

    table = pq.read_table(PARQUET)
    schema = table.schema
    rows = table.to_pylist()
    available = set(table.column_names)

    missing = sorted(set(MANDATORY_COLUMNS) - available)
    type_errors = []

    for column, expected in MANDATORY_COLUMNS.items():
        if column in available:
            actual = schema.field(column).type
            if not matches_type(actual, expected):
                type_errors.append(
                    f"{column}: expected {expected}, found {actual}"
                )

    listcost_nulls = table.column("ListCost").null_count if "ListCost" in available else None

    pricing_unit_nulls = [
        row for row in rows
        if row.get("PricingUnit") is None
    ]

    pricing_unit_by_category = {}
    for row in pricing_unit_nulls:
        category = row.get("ChargeCategory") or "UNKNOWN"
        pricing_unit_by_category[category] = (
            pricing_unit_by_category.get(category, 0) + 1
        )

    charge_class_available = "ChargeClass" in available

    if charge_class_available:
        pricing_unit_violations = [
            row for row in pricing_unit_nulls
            if row.get("ChargeCategory") in ("Usage", "Purchase")
            and row.get("ChargeClass") != "Correction"
        ]
        pricing_unit_status = (
            "PASSED" if not pricing_unit_violations else "FAILED"
        )
    else:
        pricing_unit_violations = []
        pricing_unit_status = "UNRESOLVED: ChargeClass column is missing"

    billed_total = sum(
        (row["BilledCost"] or Decimal("0") for row in rows),
        start=Decimal("0")
    )

    effective_total = sum(
        (row["EffectiveCost"] or Decimal("0") for row in rows),
        start=Decimal("0")
    )

    account_totals = {}
    subaccount_totals = {}
    service_totals = {}

    for row in rows:
        account = row.get("BillingAccountId") or "UNKNOWN"
        subaccount = row.get("SubAccountId") or "UNKNOWN"
        service = row.get("ServiceName") or "UNKNOWN"
        billed = row.get("BilledCost") or Decimal("0")

        account_totals[account] = account_totals.get(
            account, Decimal("0")
        ) + billed

        subaccount_totals[subaccount] = subaccount_totals.get(
            subaccount, Decimal("0")
        ) + billed

        service_totals[service] = service_totals.get(
            service, Decimal("0")
        ) + billed

    checks = [
        ("Parquet file exists", True),
        ("Mandatory FOCUS columns present", len(missing) == 0),
        ("Mandatory column data types", len(type_errors) == 0),
        (
            "ListCost mandatory null check",
            listcost_nulls == 0 if listcost_nulls is not None else False
        ),
        (
            "Account-level cost aggregation",
            sum(account_totals.values(), Decimal("0")) == billed_total
        ),
        (
            "Subaccount-level cost aggregation",
            sum(subaccount_totals.values(), Decimal("0")) == billed_total
        ),
        (
            "Service-level cost aggregation",
            sum(service_totals.values(), Decimal("0")) == billed_total
        ),
    ]

    passed = sum(result for _, result in checks)
    failed = len(checks) - passed

    lines = [
        "# AWS FOCUS Schema Compatibility Test",
        "",
        f"Test date: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Dataset Summary",
        "",
        f"- Parquet file: `{PARQUET.name}`",
        f"- Rows: {table.num_rows}",
        f"- Columns: {table.num_columns}",
        f"- Mandatory FOCUS columns present: {len(MANDATORY_COLUMNS) - len(missing)}/{len(MANDATORY_COLUMNS)}",
        "",
        "## Schema Checks",
        "",
    ]

    for name, result in checks:
        lines.append(f"- {'PASSED' if result else 'FAILED'}: {name}")

    lines.extend([
        "",
        "## Missing Mandatory Columns",
        "",
    ])

    lines.extend(
        [f"- `{column}`" for column in missing] if missing else ["None"]
    )

    lines.extend([
        "",
        "## Data Type Errors",
        "",
    ])

    lines.extend(
        [f"- {error}" for error in type_errors] if type_errors else ["None"]
    )

    lines.extend([
        "",
        "## ListCost Null Validation",
        "",
        f"- Null ListCost rows: {listcost_nulls}",
        "- FOCUS requires ListCost values; unresolved rows are not assigned invented prices.",
        "",
        "## PricingUnit Null Analysis",
        "",
        f"- Total null PricingUnit rows: {len(pricing_unit_nulls)}",
        f"- ChargeClass column available: {charge_class_available}",
        f"- Conditional validation status: {pricing_unit_status}",
        "",
    ])

    for category, count in sorted(pricing_unit_by_category.items()):
        lines.append(f"- {category}: {count}")

    lines.extend([
        "",
        "## Cost Summary",
        "",
        f"- BilledCost total: {billed_total}",
        f"- EffectiveCost total: {effective_total}",
        f"- Billing account groups: {len(account_totals)}",
        f"- Subaccount groups: {len(subaccount_totals)}",
        f"- Service groups: {len(service_totals)}",
        "",
        "## Billing Account Totals",
        "",
        "| BillingAccountId | BilledCost |",
        "|---|---:|",
    ])

    for account, total in sorted(account_totals.items()):
        lines.append(f"| {account} | {total} |")

    lines.extend([
        "",
        "## Subaccount Totals",
        "",
        "| SubAccountId | BilledCost |",
        "|---|---:|",
    ])

    for account, total in sorted(subaccount_totals.items()):
        lines.append(f"| {account} | {total} |")

    lines.extend([
        "",
        "## Service Totals",
        "",
        "| ServiceName | BilledCost |",
        "|---|---:|",
    ])

    for service, total in sorted(service_totals.items()):
        lines.append(f"| {service} | {total} |")

    lines.extend([
        "",
        "## Result",
        "",
        f"- Passed checks: {passed}",
        f"- Failed checks: {failed}",
        f"- Overall schema compatibility: {'PASSED' if failed == 0 else 'PARTIAL / FAILED'}",
        "",
        "## Limitations",
        "",
        "- BillingAccountName and ChargeClass are currently missing.",
        "- ListCost is null for generated unused commitment rows because no verified list price is available.",
        "- PricingUnit nullability cannot be fully validated until ChargeClass is mapped.",
        "- ContractedUnitPrice is conditional and is not treated as mandatory.",
        "- No missing source values or prices are fabricated.",
        "- This test does not establish official FOCUS conformance certification.",
        "",
        "Reference: FOCUS 1.0 Cost and Usage column specification.",
        "https://focus.finops.org/docs/specification/v1-0/columns/",
    ])

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("AWS FOCUS SCHEMA COMPATIBILITY TEST")
    print("=" * 45)

    for name, result in checks:
        print(f"{'PASSED' if result else 'FAILED'}: {name}")

    print("\nMissing mandatory columns:", missing)
    print("Data type errors:", type_errors)
    print("ListCost null rows:", listcost_nulls)
    print("PricingUnit null rows:", len(pricing_unit_nulls))
    print("PricingUnit nulls by category:", pricing_unit_by_category)
    print("PricingUnit validation:", pricing_unit_status)
    print("BilledCost total:", billed_total)
    print("EffectiveCost total:", effective_total)
    print("Billing account groups:", len(account_totals))
    print("Subaccount groups:", len(subaccount_totals))
    print("Service groups:", len(service_totals))
    print(f"\nPassed checks: {passed}")
    print(f"Failed checks: {failed}")
    print("Overall:", "PASSED" if failed == 0 else "PARTIAL / FAILED")
    print("Report:", REPORT)


if __name__ == "__main__":
    main()
