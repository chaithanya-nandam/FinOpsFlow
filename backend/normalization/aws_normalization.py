
from pathlib import Path
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

import pyarrow as pa
import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data" / "processed" / "aws" / "aws_cur_processed.parquet"
OUTPUT_DIR = ROOT / "data" / "processed" / "aws"
OUTPUT = OUTPUT_DIR / "aws_cur_focus.parquet"
REPORT = ROOT / "reports" / "aws_normalization_report.md"


def value(row, column):
    result = row.get(column)

    if result is None:
        return None

    result = str(result).strip()
    return result if result else None


def decimal_value(raw):
    if raw is None:
        return None

    try:
        return Decimal(str(raw))
    except (InvalidOperation, ValueError):
        return None


def currency_value(raw):
    if raw is None:
        return None

    currency = str(raw).strip().upper()

    if len(currency) != 3 or not currency.isalpha():
        return None

    return currency


def timestamp_value(raw):
    if raw is None:
        return None

    try:
        parsed = datetime.fromisoformat(
            str(raw).replace("Z", "+00:00")
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed

    except ValueError:
        return None


def service_category(row):
    product = (value(row, "line_item_product_code") or "").lower()
    name = (value(row, "product_product_name") or "").lower()

    if "ec2" in product or "elastic compute" in name:
        return "Compute"

    if "s3" in product or "storage" in name:
        return "Storage"

    if "rds" in product or "database" in name:
        return "Database"

    if "lambda" in product:
        return "Compute"

    if "cloudwatch" in product or "cloudtrail" in product:
        return "Management and Governance"

    if "vpc" in product or "cloudfront" in product:
        return "Networking"

    return "Other"


def charge_category(row):
    item_type = value(row, "line_item_line_item_type") or ""

    if item_type in ("Usage", "DiscountedUsage"):
        return "Usage"

    if item_type in ("RIFee", "Fee"):
        return "Purchase"

    if item_type in ("Credit", "Refund"):
        return "Adjustment"

    return "Adjustment"


def effective_cost(row):
    item_type = value(row, "line_item_line_item_type")

    if item_type == "DiscountedUsage":
        return decimal_value(
            value(row, "reservation_effective_cost")
        )

    if item_type == "RIFee":
        return Decimal("0")

    return decimal_value(
        value(row, "line_item_unblended_cost")
    )


def normalize_row(row):
    billed_cost = decimal_value(
        value(row, "line_item_unblended_cost")
    )

    effective = effective_cost(row)

    public_cost = decimal_value(
        value(row, "pricing_public_on_demand_cost")
    )

    item_type = value(row, "line_item_line_item_type")

    return {
        "BillingAccountId": value(
            row, "bill_payer_account_id"
        ),

        "BillingAccountName": None,

        "BillingCurrency": currency_value(
            value(row, "line_item_currency_code")
        ),

        "BillingPeriodStart": timestamp_value(
            value(row, "bill_billing_period_start_date")
        ),

        "BillingPeriodEnd": timestamp_value(
            value(row, "bill_billing_period_end_date")
        ),

        "ChargeCategory": charge_category(row),

        "ChargeClass": None,

        "ChargeDescription": value(
            row, "line_item_line_item_description"
        ),

        "ChargePeriodStart": timestamp_value(
            value(row, "line_item_usage_start_date")
        ),

        "ChargePeriodEnd": timestamp_value(
            value(row, "line_item_usage_end_date")
        ),

        "BilledCost": billed_cost,

        "EffectiveCost": effective,

        "ListCost": (
            public_cost
            if public_cost is not None
            else billed_cost
        ),

        "InvoiceIssuer": value(
            row, "line_item_legal_entity"
        ),

        "PricingQuantity": decimal_value(
            value(row, "line_item_usage_amount")
        ),

        "PricingUnit": value(
            row, "pricing_unit"
        ),

        "Provider": "AWS",

        "Publisher": "AWS",

        "ServiceName": value(
            row, "product_product_name"
        ),

        "ServiceCategory": service_category(row),

        "SubAccountId": value(
            row, "line_item_usage_account_id"
        ),

        "ResourceId": value(
            row, "line_item_resource_id"
        ),

        "RegionId": value(
            row, "product_region"
        ),

        "SkuId": value(
            row, "product_sku"
        ),

        "SkuPriceId": value(
            row, "pricing_rate_id"
        ),

        "AvailabilityZone": value(
            row, "line_item_availability_zone"
        ),

        "CommitmentDiscountId": value(
            row, "reservation_reservation_a_r_n"
        ),

        "CommitmentDiscountStatus": (
            "Used"
            if item_type == "DiscountedUsage"
            else None
        ),

        "x_AWSLineItemType": item_type,

        "x_AWSProductCode": value(
            row, "line_item_product_code"
        ),
    }


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(
            f"Source Parquet not found: {SOURCE}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)

    table = pq.read_table(SOURCE)
    source_rows = table.to_pylist()

    normalized_rows = [
        normalize_row(row)
        for row in source_rows
    ]

    unused_rows_added = 0

    for row in source_rows:

        if value(
            row, "line_item_line_item_type"
        ) != "RIFee":
            continue

        unused_upfront = decimal_value(
            value(
                row,
                "reservation_unused_amortized_upfront_fee_for_billing_period"
            )
        ) or Decimal("0")

        unused_recurring = decimal_value(
            value(
                row,
                "reservation_unused_recurring_fee"
            )
        ) or Decimal("0")

        unused_cost = unused_upfront + unused_recurring

        if unused_cost <= 0:
            continue

        unused_row = normalize_row(row)

        unused_row.update({
            "ChargeCategory": "Usage",

            "ChargeDescription": (
                "Unused Reserved Instance commitment cost"
            ),

            "BilledCost": Decimal("0"),

            "EffectiveCost": unused_cost,

            "CommitmentDiscountStatus": "Unused",

            "PricingQuantity": decimal_value(
                value(row, "reservation_unused_quantity")
            ),
        })

        # Preserve the source-derived ListCost.
        # The three source RIFee records contain 0.0.
        normalized_rows.append(unused_row)

        unused_rows_added += 1

    output_table = pa.Table.from_pylist(
        normalized_rows
    )

    # Explicitly enforce String types for nullable FOCUS columns.
    for column in [
        "BillingAccountName",
        "ChargeClass"
    ]:
        column_index = output_table.schema.get_field_index(
            column
        )

        string_array = pa.array(
            [row[column] for row in normalized_rows],
            type=pa.string()
        )

        output_table = output_table.set_column(
            column_index,
            column,
            string_array
        )

    pq.write_table(
        output_table,
        OUTPUT,
        compression="snappy"
    )

    read_back = pq.read_table(OUTPUT)

    billed_total = sum(
        (
            row["BilledCost"] or Decimal("0")
        )
        for row in normalized_rows
    )

    effective_total = sum(
        (
            row["EffectiveCost"] or Decimal("0")
        )
        for row in normalized_rows
    )

    list_total = sum(
        (
            row["ListCost"] or Decimal("0")
        )
        for row in normalized_rows
    )

    missing_billed = sum(
        row["BilledCost"] is None
        for row in normalized_rows
    )

    missing_effective = sum(
        row["EffectiveCost"] is None
        for row in normalized_rows
    )

    missing_list = sum(
        row["ListCost"] is None
        for row in normalized_rows
    )

    missing_account_name = sum(
        row["BillingAccountName"] is None
        for row in normalized_rows
    )

    missing_charge_class = sum(
        row["ChargeClass"] is None
        for row in normalized_rows
    )

    used_count = sum(
        row["CommitmentDiscountStatus"] == "Used"
        for row in normalized_rows
    )

    unused_count = sum(
        row["CommitmentDiscountStatus"] == "Unused"
        for row in normalized_rows
    )

    currency_counts = {}

    for row in normalized_rows:
        currency = row["BillingCurrency"]

        if currency:
            currency_counts[currency] = (
                currency_counts.get(currency, 0) + 1
            )

    missing_currency = sum(
        row["BillingCurrency"] is None
        for row in normalized_rows
    )

    expected_effective_total = Decimal(
        "539.8499667354"
    )

    read_back_verified = (
        read_back.num_rows == len(normalized_rows)
        and read_back.num_columns == output_table.num_columns
    )

    report = f"""# AWS FOCUS-Aligned Normalization Report

## Dataset

- Source: `{SOURCE.name}`
- Output: `{OUTPUT.name}`
- Source rows: {len(source_rows)}
- Unused commitment rows added: {unused_rows_added}
- Normalized rows: {len(normalized_rows)}
- Output columns: {len(read_back.column_names)}

## Cost Summary

- BilledCost total: {billed_total}
- EffectiveCost total: {effective_total}
- Expected AWS amortized cost reference: {expected_effective_total}
- EffectiveCost reconciliation difference: {effective_total - expected_effective_total}
- ListCost total: {list_total}

## Currency Standardization

- Currency codes: {currency_counts}
- Missing or invalid currency values: {missing_currency}
- Currency handling: Trimmed whitespace, converted codes to uppercase, and checked three-letter format.

## Commitment Validation

- Used commitment rows: {used_count}
- Unused commitment rows: {unused_count}

## Required Field Analysis

- Missing BilledCost values: {missing_billed}
- Missing EffectiveCost values: {missing_effective}
- Missing ListCost values: {missing_list}
- Null BillingAccountName values: {missing_account_name}
- Null ChargeClass values: {missing_charge_class}

## FOCUS Column Handling

- BillingAccountName: Column added as String. The source CUR does not provide an account display name.
- ChargeClass: Column added as String. Null values are retained because the source does not identify previous-period corrections.
- ListCost: Source public on-demand cost is retained, including explicit zero values on RIFee records.
- ContractedCost: Unresolved. No verified mapping has been established.
- PricingUnit: Source values are retained; blank source values remain null.

## Read-back Verification

- Parquet read-back rows: {read_back.num_rows}
- Parquet read-back columns: {read_back.num_columns}
- Read-back verification: {"PASSED" if read_back_verified else "FAILED"}

## Known Limitations

- ContractedCost is a mandatory FOCUS 1.0 column and remains unresolved.
- BillingAccountName is null because the source dataset does not provide the display name.
- ChargeClass cannot identify corrections to previously invoiced periods from the available source fields.
- ListCost fallback to BilledCost is not a verified list-price calculation.
- The generated unused commitment rows retain the source RIFee ListCost value; this does not independently verify a list price for unused commitment capacity.
- PricingUnit is missing on some source records.
- Currency validation checks format only, not official ISO 4217 assignment.
- ChargeCategory and ServiceCategory are prototype mappings.
- Strict FOCUS 1.0 compliance has not been established.
"""

    REPORT.write_text(
        report,
        encoding="utf-8"
    )

    print("AWS NORMALIZATION COMPLETED")
    print("=" * 45)

    print(f"Source rows: {len(source_rows)}")
    print(f"Unused commitment rows added: {unused_rows_added}")
    print(f"Normalized rows: {len(normalized_rows)}")
    print(f"Output columns: {len(read_back.column_names)}")

    print(f"BilledCost total: {billed_total}")
    print(f"EffectiveCost total: {effective_total}")
    print(f"Expected EffectiveCost reference: {expected_effective_total}")
    print(f"ListCost total: {list_total}")

    print(f"Currency codes: {currency_counts}")
    print(f"Missing or invalid currency values: {missing_currency}")

    print(f"Used commitment rows: {used_count}")
    print(f"Unused commitment rows: {unused_count}")

    print(f"Missing BilledCost: {missing_billed}")
    print(f"Missing EffectiveCost: {missing_effective}")
    print(f"Missing ListCost: {missing_list}")

    print(f"Null BillingAccountName: {missing_account_name}")
    print(f"Null ChargeClass: {missing_charge_class}")

    print(f"Read-back verification: {read_back_verified}")

    print(f"Output: {OUTPUT}")
    print(f"Report: {REPORT}")


if __name__ == "__main__":
    main()
