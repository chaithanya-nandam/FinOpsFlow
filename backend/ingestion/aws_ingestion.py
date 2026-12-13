
import csv
import json
import logging
import sqlite3
import tempfile
import hashlib

from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "aws"
    / "Dec2018-WorkshopCUR-00001.csv"
)

REPORT_DIR = PROJECT_ROOT / "reports"
REJECT_FILE = REPORT_DIR / "aws_rejected_records.jsonl"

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


def reject_record(report, row_number, reason):
    report.write(json.dumps({
        "row_number": row_number,
        "reason": reason
    }) + "\n")


def read_aws_cur(file_path=DEFAULT_FILE):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"AWS CUR file not found: {file_path}"
        )

    if file_path.stat().st_size == 0:
        raise ValueError("AWS CUR file is empty.")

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

        connection = sqlite3.connect(database_path)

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

                missing_columns = [
                    column for column in REQUIRED_COLUMNS
                    if column not in reader.fieldnames
                ]

                if missing_columns:
                    raise ValueError(
                        f"Required columns missing: {missing_columns}"
                    )

                logging.info("Starting AWS CUR validation.")

                for row in reader:
                    total_rows += 1
                    reason = None

                    if None in row:
                        malformed_rows += 1
                        reason = "Malformed row: extra fields"

                    elif any(
                        row.get(column) is None
                        or row[column].strip() == ""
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
                        reject_record(
                            report,
                            total_rows + 1,
                            reason
                        )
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

                        reject_record(
                            report,
                            total_rows + 1,
                            "Exact duplicate record"
                        )
                        continue

                    cost_total += Decimal(
                        row["line_item_unblended_cost"].strip()
                    )

                    valid_rows += 1

            connection.commit()

        finally:
            connection.close()

    summary = {
        "file": file_path.name,
        "total_rows": total_rows,
        "valid_rows": valid_rows,
        "invalid_rows": invalid_rows,
        "blank_required_values": blank_values,
        "invalid_dates": invalid_dates,
        "invalid_numbers": invalid_numbers,
        "malformed_rows": malformed_rows,
        "duplicate_rows": duplicate_rows,
        "unblended_cost_total": str(cost_total),
        "rejection_report": str(
            REJECT_FILE.relative_to(PROJECT_ROOT)
        )
    }

    logging.info("AWS CUR validation completed.")

    return summary


def main():
    try:
        summary = read_aws_cur()

        print("\nAWS BILLING VALIDATION REPORT")
        print("=" * 45)

        for key, value in summary.items():
            print(f"{key}: {value}")

    except (FileNotFoundError, ValueError, OSError, sqlite3.Error) as error:
        logging.error("AWS ingestion failed: %s", error)


if __name__ == "__main__":
    main()
