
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
    / "Dec2018-WorkshopCUR-00001.csv"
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

    logging.info("Reading AWS CUR file: %s", file_path.name)

    total_rows = 0
    valid_rows = 0
    invalid_rows = 0

    with file_path.open(
        "r",
        encoding="utf-8-sig",
        errors="replace",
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
            column for column in REQUIRED_COLUMNS
            if column not in headers
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        for row in reader:
            if not row or all(value is None or not value.strip()
                              for value in row.values()):
                continue

            total_rows += 1

            if any(row.get(column) is None
                   for column in REQUIRED_COLUMNS):
                invalid_rows += 1
            else:
                valid_rows += 1

    result = {
        "file_name": file_path.name,
        "file_size_bytes": file_path.stat().st_size,
        "delimiter": delimiter,
        "columns": headers,
        "total_columns": len(headers),
        "total_rows": total_rows,
        "valid_rows": valid_rows,
        "invalid_rows": invalid_rows,
        "missing_required_columns": missing_columns
    }

    logging.info("AWS CUR ingestion completed.")

    return result


def main():
    try:
        result = read_aws_cur(DEFAULT_FILE)

        print("\nAWS BILLING INGESTION SUMMARY")
        print("=" * 40)
        print("File:", result["file_name"])
        print("File size:", round(
            result["file_size_bytes"] / (1024 * 1024), 2
        ), "MB")
        print("Delimiter:", repr(result["delimiter"]))
        print("Total columns:", result["total_columns"])
        print("Total rows:", result["total_rows"])
        print("Valid rows:", result["valid_rows"])
        print("Invalid rows:", result["invalid_rows"])

        print("\nMissing required columns:",
              result["missing_required_columns"])

        print("\nAWS CUR ingestion test completed successfully.")

    except (FileNotFoundError, ValueError, OSError) as error:
        logging.error("Ingestion failed: %s", error)


if __name__ == "__main__":
    main()
