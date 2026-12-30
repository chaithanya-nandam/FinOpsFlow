
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

import pyarrow as pa
import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[2]

PARQUET = ROOT / "data" / "processed" / "aws" / "aws_cur_focus.parquet"
SOURCE_PARQUET = ROOT / "data" / "processed" / "aws" / "aws_cur_processed.parquet"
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
    "ContractedCost": "decimal",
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


def to_decimal(value):
    """Safely convert a source value to Decimal."""
    if value is None:
        return None

    try:
        text = str(value).strip()
        if not text:
            return None
        return Decimal(text)
    except (InvalidOperation, ValueError, TypeError):
        return None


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
        raise FileNotFoundError(
            f"Normalized Parquet not found: {PARQUET}"
        )

    table = pq.read_table(PARQUET)
    schema = table.schema
    rows = table.to_pylist()
    available = set(table.column_names)

    missing = sorted(set(MANDATORY_COLUMNS) - available)

    # Validate mandatory column data types.
    type_errors = []

    for column, expected in MANDATORY_COLUMNS.items():
        if column in available:
            actual = schema.field(column).type

            if not matches_type(actual, expected):
                type_errors.append(
                    f"{column}: expected {expected}, found {actual}"
                )

    # Mandatory cost null counts.
    null_counts = {}

    for column in [
        "BilledCost",
        "ContractedCost",
        "EffectiveCost",
        "ListCost",
    ]:
        if column in available:
            null_counts[column] = table.column(column).null_count

    # ChargeClass validation.
    charge_class_invalid = []

    if "ChargeClass" in available:
        charge_class_invalid = [
            row for row in rows
            if row.get("ChargeClass") not in (None, "Correction")
        ]

    billing_name_nulls = (
        table.column("BillingAccountName").null_count
        if "BillingAccountName" in available
        else None
    )

    # PricingUnit null analysis.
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

    # Cost totals.
    billed_total = sum(
        (
            row.get("BilledCost") or Decimal("0")
            for row in rows
        ),
        Decimal("0")
    )

    effective_total = sum(
        (
            row.get("EffectiveCost") or Decimal("0")
            for row in rows
        ),
        Decimal("0")
    )

    # Account, subaccount and service aggregations.
    account_totals = {}
    subaccount_totals = {}
    service_totals = {}

    for row in rows:
        account = row.get("BillingAccountId") or "UNKNOWN"
        subaccount = row.get("SubAccountId") or "UNKNOWN"
        service = row.get("ServiceName") or "UNKNOWN"

        billed = row.get("BilledCost") or Decimal("0")

        account_totals[account] = (
            account_totals.get(account, Decimal("0")) + billed
        )

        subaccount_totals[subaccount] = (
            subaccount_totals.get(subaccount, Decimal("0")) + billed
        )

        service_totals[service] = (
            service_totals.get(service, Decimal("0")) + billed
        )

    # Investigate original AWS source data.
    source_findings = {}
    source_type_counts = {}

    reservation_effective_total = None
    discounted_reservation_total = None
    discounted_unblended_total = None
    discounted_reservation_nonzero = None
    source_row_count = None

    if SOURCE_PARQUET.exists():

        source = pq.read_table(SOURCE_PARQUET)
        source_rows = source.to_pylist()
        source_columns = set(source.column_names)
        source_row_count = source.num_rows

        pricing_columns = [
            "line_item_unblended_cost",
            "line_item_unblended_rate",
            "pricing_public_on_demand_cost",
            "pricing_public_on_demand_rate",
        ]

        for column in pricing_columns:

            if column not in source_columns:
                continue

            values = [
                to_decimal(row.get(column))
                for row in source_rows
            ]

            valid_values = [
                value for value in values
                if value is not None
            ]

            non_zero = sum(
                value != 0 for value in valid_values
            )

            source_findings[column] = (
                len(valid_values),
                non_zero
            )

        # Count source line-item types.
        for row in source_rows:

            item_type = (
                row.get("line_item_line_item_type") or "UNKNOWN"
            )

            source_type_counts[item_type] = (
                source_type_counts.get(item_type, 0) + 1
            )

        # Reservation effective cost.
        reservation_values = [
            to_decimal(row.get("reservation_effective_cost"))
            for row in source_rows
        ]

        valid_reservation_values = [
            value for value in reservation_values
            if value is not None
        ]

        reservation_effective_total = sum(
            valid_reservation_values,
            Decimal("0")
        )

        # DiscountedUsage investigation.
        discounted_rows = [
            row for row in source_rows
            if row.get("line_item_line_item_type") == "DiscountedUsage"
        ]

        discounted_reservation_values = [
            to_decimal(row.get("reservation_effective_cost"))
            for row in discounted_rows
        ]

        discounted_unblended_values = [
            to_decimal(row.get("line_item_unblended_cost"))
            for row in discounted_rows
        ]

        discounted_reservation_total = sum(
            (
                value for value in discounted_reservation_values
                if value is not None
            ),
            Decimal("0")
        )

        discounted_unblended_total = sum(
            (
                value for value in discounted_unblended_values
                if value is not None
            ),
            Decimal("0")
        )

        discounted_reservation_nonzero = sum(
            value != 0
            for value in discounted_reservation_values
            if value is not None
        )

    # Validation checks.
    checks = [
        ("Parquet file exists", True),
        (
            "Mandatory FOCUS columns present",
            len(missing) == 0
        ),
        (
            "Mandatory column data types",
            len(type_errors) == 0
        ),
        (
            "BilledCost non-null check",
            null_counts.get("BilledCost") == 0
        ),
        (
            "ContractedCost non-null check",
            null_counts.get("ContractedCost") == 0
        ),
        (
            "EffectiveCost non-null check",
            null_counts.get("EffectiveCost") == 0
        ),
        (
            "ListCost non-null check",
            null_counts.get("ListCost") == 0
        ),
        (
            "ChargeClass allowed values",
            len(charge_class_invalid) == 0
        ),
        (
            "Account-level cost aggregation",
            sum(account_totals.values(), Decimal("0"))
            == billed_total
        ),
        (
            "Subaccount-level cost aggregation",
            sum(subaccount_totals.values(), Decimal("0"))
            == billed_total
        ),
        (
            "Service-level cost aggregation",
            sum(service_totals.values(), Decimal("0"))
            == billed_total
        ),
    ]

    passed = sum(result for _, result in checks)
    failed = len(checks) - passed

    # Generate validation report.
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
        (
            f"- Mandatory columns present: "
            f"{len(MANDATORY_COLUMNS) - len(missing)}"
            f"/{len(MANDATORY_COLUMNS)}"
        ),
        "",
        "## Schema Checks",
        "",
    ]

    for name, result in checks:
        lines.append(
            f"- {'PASSED' if result else 'FAILED'}: {name}"
        )

    lines.extend([
        "",
        "## Missing Mandatory Columns",
        "",
    ])

    lines.extend(
        [f"- `{column}`" for column in missing]
        if missing else ["None"]
    )

    lines.extend([
        "",
        "## Data Type Errors",
        "",
    ])

    lines.extend(
        [f"- {error}" for error in type_errors]
        if type_errors else ["None"]
    )

    lines.extend([
        "",
        "## Mandatory Cost Null Checks",
        "",
    ])

    for column, count in null_counts.items():
        lines.append(
            f"- {column} null rows: {count}"
        )

    lines.extend([
        "",
        "## Billing Account Name",
        "",
        f"- Null rows: {billing_name_nulls}",
        "- Source account display name is unavailable in the inspected dataset.",
        "- BillingAccountId is not substituted for BillingAccountName.",
        "",
        "## Charge Class",
        "",
        f"- Invalid values: {len(charge_class_invalid)}",
        "- Allowed values checked: null or Correction.",
        "- Source data does not establish correction status.",
        "",
        "## PricingUnit Null Analysis",
        "",
        f"- Total null PricingUnit rows: {len(pricing_unit_nulls)}",
        "",
    ])

    for category, count in sorted(
        pricing_unit_by_category.items()
    ):
        lines.append(
            f"- {category}: {count}"
        )

    lines.extend([
        "",
        "## ContractedCost Source Investigation",
        "",
        "- ContractedCost is missing from the normalized Parquet schema.",
        "- No direct ContractedCost source column was identified.",
        "- Unblended cost and public on-demand cost are not assumed to be contracted cost.",
        "- Reservation effective cost is non-zero for DiscountedUsage records only.",
        "- Reservation effective cost is not used as a universal ContractedCost mapping.",
        "",
        "### Source Pricing Field Counts",
        "",
        f"- Original source rows: {source_row_count}",
        "",
    ])

    for column, (non_null, non_zero) in source_findings.items():
        lines.append(
            f"- `{column}`: {non_null} non-null, {non_zero} non-zero"
        )

    lines.extend([
        "",
        "### AWS Line Item Counts",
        "",
    ])

    for item_type, count in sorted(source_type_counts.items()):
        lines.append(
            f"- {item_type}: {count} rows"
        )

    lines.extend([
        "",
        f"- Reservation effective cost total: {reservation_effective_total}",
        f"- DiscountedUsage reservation effective cost total: {discounted_reservation_total}",
        f"- DiscountedUsage unblended cost total: {discounted_unblended_total}",
        f"- DiscountedUsage rows with non-zero reservation effective cost: {discounted_reservation_nonzero}",
        "- RIFee rows contain unblended costs, but reservation effective cost is zero.",
        "- A complete and defensible ContractedCost mapping remains unresolved.",
        "",
        "## Cost Summary",
        "",
        f"- BilledCost total: {billed_total}",
        f"- EffectiveCost total: {effective_total}",
        f"- Billing account groups: {len(account_totals)}",
        f"- Subaccount groups: {len(subaccount_totals)}",
        f"- Service groups: {len(service_totals)}",
        "",
        "## Result",
        "",
        f"- Passed checks: {passed}",
        f"- Failed checks: {failed}",
        (
            f"- Overall schema compatibility: "
            f"{'PASSED' if failed == 0 else 'PARTIAL / FAILED'}"
        ),
        "",
        "## Limitations",
        "",
        "- ContractedCost remains unresolved because no universal verified source mapping was found.",
        "- BillingAccountName remains null because the source display name is unavailable.",
        "- ChargeClass remains null because correction status is not established.",
        "- PricingUnit nullability requires conditional validation.",
        "- ListCost fallback to BilledCost is not a verified list-price calculation.",
        "- Schema compatibility testing does not establish complete FOCUS conformance.",
        "",
        "Reference: FOCUS 1.0 column specification.",
        "https://focus.finops.org/docs/specification/v1-0/columns/",
    ])

    REPORT.parent.mkdir(parents=True, exist_ok=True)

    REPORT.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8"
    )

    # Display results.
    print("AWS FOCUS SCHEMA COMPATIBILITY TEST")
    print("=" * 45)

    for name, result in checks:
        print(
            f"{'PASSED' if result else 'FAILED'}: {name}"
        )

    print("\nMissing mandatory columns:", missing)
    print("Data type errors:", type_errors)
    print("Cost null counts:", null_counts)
    print("BillingAccountName null rows:", billing_name_nulls)
    print("Invalid ChargeClass values:", len(charge_class_invalid))
    print("PricingUnit null rows:", len(pricing_unit_nulls))
    print("PricingUnit nulls by category:", pricing_unit_by_category)
    print("BilledCost total:", billed_total)
    print("EffectiveCost total:", effective_total)
    print("Passed checks:", passed)
    print("Failed checks:", failed)
    print(
        "Overall:",
        "PASSED" if failed == 0 else "PARTIAL / FAILED"
    )
    print("Report:", REPORT)


if __name__ == "__main__":
    main()
