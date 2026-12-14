
import csv
import json
import logging
import sqlite3
import tempfile
import hashlib

from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation

import pyarrow as pa
import pyarrow.parquet as pq

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "aws"
    / "Dec2018-WorkshopCUR-00001.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "aws"
OUTPUT_FILE = OUTPUT_DIR / "aws_cur_processed.parquet"

REPORT_DIR = PROJECT_ROOT / "reports"
REJECT_FILE = REPORT_DIR / "aws_rejected_records.jsonl"

BATCH_SIZE = 1000

REQUIRED_COLUMNS = [
    "line_item_usage_start_date",
    "line_item_usage_end_date",
    "line_item_product_code",
    "line_item_usage_account_id",
    "line_item_usage_amount",
    "line_item_unblended_cost",
    "line_item_currency_code",
]

DATE_FORMAT = "%Y-%m-%d %H:%M:%S.%f"

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def validate_date(value):
    try:
        datetime.strptime(value.strip(), DATE_FORMAT)
        return True
    except (ValueError, AttributeError):
        return False


def validate_decimal(value):
    try:
        number = Decimal(value.strip())
        return number.is_finite()
    except (InvalidOperation, ValueError, AttributeError):
        return False


def write_batch(writer, batch, schema):
    if not batch:
        return

    table = pa.Table.from_pylist(
        batch,
        schema=schema
    )

    writer.write_table(table)


def process_aws_cur(file_path=DEFAULT_FILE):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"AWS CUR file not found: {file_path}"
        )

    if file_path.stat().st_size == 0:
        raise ValueError("AWS CUR file is empty.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    total_rows = 0
    valid_rows = 0
    invalid_rows = 0
    blank_values = 0
    invalid_dates = 0
    invalid_numbers = 0
    malformed_rows = 0
    duplicate_rows = 0

    cost_total = Decimal("0")

    with tempfile.TemporaryDirectory() as temp_dir:

        database_path = Path(temp_dir) / "duplicates.db"
        temporary_output = Path(temp_dir) / "output.parquet"

        connection = sqlite3.connect(database_path)
        writer = None

        try:
            connection.execute("""
                CREATE TABLE seen_records (
                    fingerprint TEXT PRIMARY KEY
                )
            """)

            with open(
                file_path,
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as source, open(
                REJECT_FILE,
                "w",
                encoding="utf-8"
            ) as report:

                reader = csv.DictReader(source)

                if not reader.fieldnames:
                    raise ValueError("CSV headers are missing.")

                columns = reader.fieldnames

                if len(columns) != len(set(columns)):
                    raise ValueError("CSV contains duplicate column names.")

                missing_columns = [
                    column for column in REQUIRED_COLUMNS
                    if column not in columns
                ]

                if missing_columns:
                    raise ValueError(
                        f"Required columns missing: {missing_columns}"
                    )

                schema = pa.schema([
                    pa.field(column, pa.string())
                    for column in columns
                ])

                writer = pq.ParquetWriter(
                    temporary_output,
                    schema,
                    compression="snappy"
                )

                batch = []

                logging.info("Starting AWS CUR processing.")

                for row in reader:
                    total_rows += 1
                    reason = None

                    if None in row or any(
                        row.get(column) is None for column in columns
                    ):
                        malformed_rows += 1
                        reason = "Malformed row: incorrect field count"

                    elif any(
                        row[column].strip() == ""
                        for column in REQUIRED_COLUMNS
                    ):
                        blank_values += 1
                        reason = "Blank required field"

                    elif (
                        not validate_date(
                            row["line_item_usage_start_date"]
                        )
                        or not validate_date(
                            row["line_item_usage_end_date"]
                        )
                    ):
                        invalid_dates += 1
                        reason = "Invalid date format"

                    elif (
                        not validate_decimal(
                            row["line_item_usage_amount"]
                        )
                        or not validate_decimal(
                            row["line_item_unblended_cost"]
                        )
                    ):
                        invalid_numbers += 1
                        reason = "Invalid numeric value"

                    if reason:
                        invalid_rows += 1

                        report.write(json.dumps({
                            "row_number": total_rows + 1,
                            "reason": reason
                        }) + "\n")

                        continue

                    row_text = json.dumps(
                        row,
                        sort_keys=True,
                        ensure_ascii=False
                    )

                    fingerprint = hashlib.sha256(
                        row_text.encode("utf-8")
                    ).hexdigest()

                    try:
                        connection.execute(
                            "INSERT INTO seen_records VALUES (?)",
                            (fingerprint,)
                        )

                    except sqlite3.IntegrityError:
                        duplicate_rows += 1
                        invalid_rows += 1

                        report.write(json.dumps({
                            "row_number": total_rows + 1,
                            "reason": "Exact duplicate record"
                        }) + "\n")

                        continue

                    batch.append(row)

                    cost_total += Decimal(
                        row["line_item_unblended_cost"].strip()
                    )

                    valid_rows += 1

                    if len(batch) >= BATCH_SIZE:
                        write_batch(writer, batch, schema)
                        batch.clear()

                if batch:
                    write_batch(writer, batch, schema)

                connection.commit()

            writer.close()
            writer = None

        finally:
            if writer is not None:
                writer.close()

            connection.close()

        temporary_output.replace(OUTPUT_FILE)

    logging.info("AWS CUR Parquet processing completed.")

    return {
        "source_file": file_path.name,
        "total_rows": total_rows,
        "valid_rows": valid_rows,
        "invalid_rows": invalid_rows,
        "blank_required_values": blank_values,
        "invalid_dates": invalid_dates,
        "invalid_numbers": invalid_numbers,
        "malformed_rows": malformed_rows,
        "duplicate_rows": duplicate_rows,
        "unblended_cost_total": str(cost_total),
        "parquet_file": str(
            OUTPUT_FILE.relative_to(PROJECT_ROOT)
        ),
    }


def verify_parquet():

    if not OUTPUT_FILE.exists():
        raise FileNotFoundError("Parquet output was not created.")

    parquet_file = pq.ParquetFile(OUTPUT_FILE)

    parquet_rows = 0
    parquet_cost_total = Decimal("0")
    required_nulls = 0

    parquet_columns = parquet_file.schema.names

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in parquet_columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns missing from Parquet: {missing_columns}"
        )

    for batch in parquet_file.iter_batches(
        batch_size=BATCH_SIZE
    ):

        parquet_rows += batch.num_rows

        for column in REQUIRED_COLUMNS:
            column_index = batch.schema.get_field_index(column)
            required_nulls += batch.column(column_index).null_count

        cost_index = batch.schema.get_field_index(
            "line_item_unblended_cost"
        )

        cost_values = batch.column(cost_index).to_pylist()

        for value in cost_values:

            if value is None or not validate_decimal(value):
                raise ValueError(
                    "Invalid cost value found in Parquet output."
                )

            parquet_cost_total += Decimal(value.strip())

    return {
        "parquet_exists": True,
        "parquet_rows": parquet_rows,
        "parquet_columns": len(parquet_columns),
        "required_column_nulls": required_nulls,
        "parquet_cost_total": str(parquet_cost_total),
        "file_size_mb": round(
            OUTPUT_FILE.stat().st_size / (1024 * 1024),
            2
        ),
    }


def main():

    try:
        summary = process_aws_cur()

        print("\nAWS BILLING INGESTION REPORT")
        print("=" * 45)

        for key, value in summary.items():
            print(f"{key}: {value}")

        verification = verify_parquet()

        print("\nPARQUET VERIFICATION")
        print("=" * 45)

        for key, value in verification.items():
            print(f"{key}: {value}")

        if verification["parquet_rows"] != summary["valid_rows"]:
            raise ValueError(
                "Parquet row count does not match valid CSV rows."
            )

        if Decimal(
            verification["parquet_cost_total"]
        ) != Decimal(
            summary["unblended_cost_total"]
        ):
            raise ValueError(
                "Parquet cost total does not match CSV cost total."
            )

        if verification["required_column_nulls"] != 0:
            raise ValueError(
                "Required columns contain null values."
            )

        print("\nREAD-BACK VERIFICATION: PASSED")
        print(
            "Parquet row count and cost total match "
            "the CSV validation."
        )

    except Exception as error:
        logging.exception("AWS ingestion failed: %s", error)
        raise


if __name__ == "__main__":
    main()
