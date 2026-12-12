
import csv
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "aws"
    / "synthetic_aws_cur_sample.csv"
)

REQUIRED_COLUMNS = [
    "line_item_usage_start_date",
    "line_item_usage_end_date",
    "line_item_product_code",
    "line_item_usage_account_id",
    "line_item_usage_amount",
    "line_item_unblended_cost",
    "line_item_currency_code"
]


def read_aws_cur(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"AWS CUR file not found: {file_path}"
        )

    if file_path.stat().st_size == 0:
        raise ValueError("The CSV file is empty.")

    logging.info("Reading AWS CUR CSV: %s", file_path.name)

    with file_path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        sample = file.read(8192)
        file.seek(0)

        try:
            dialect = csv.Sniffer().sniff(
                sample,
                delimiters=",;\t|"
            )
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = ","

        reader = csv.DictReader(
            file,
            delimiter=delimiter
        )

        if not reader.fieldnames:
            raise ValueError("CSV headers are missing.")

        headers = [
            header.strip() if header else ""
            for header in reader.fieldnames
        ]

        reader.fieldnames = headers

        missing_columns = [
            column
            for column in REQUIRED_COLUMNS
            if column not in headers
        ]

        rows = []
        for row in reader:
            rows.append(row)

        result = {
            "file_name": file_path.name,
            "file_size_bytes": file_path.stat().st_size,
            "delimiter": delimiter,
            "columns": headers,
            "total_rows": len(rows),
            "missing_required_columns": missing_columns,
            "rows": rows
        }

    logging.info("CSV reading completed successfully.")

    return result


def main():
    try:
        result = read_aws_cur(DEFAULT_FILE)

        print("\nAWS BILLING INGESTION SUMMARY")
        print("--------------------------------")
        print("File:", result["file_name"])
        print("File size:", result["file_size_bytes"], "bytes")
        print("Delimiter:", repr(result["delimiter"]))
        print("Total columns:", len(result["columns"]))
        print("Total data rows:", result["total_rows"])

        print("\nColumn names:")
        for column in result["columns"]:
            print("-", column)

        if result["missing_required_columns"]:
            print("\nMissing required columns:")
            for column in result["missing_required_columns"]:
                print("-", column)
        else:
            print("\nAll expected columns are present.")

        print("\nAWS CUR ingestion test completed.")

    except (FileNotFoundError, ValueError, OSError) as error:
        logging.error("Ingestion failed: %s", error)


if __name__ == "__main__":
    main()
