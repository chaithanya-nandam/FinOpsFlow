
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

CSV_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "aws"
    / "Dec2018-WorkshopCUR-00001.csv"
)


def inspect_csv():
    if not CSV_FILE.exists():
        print("ERROR: AWS CUR file not found.")
        print(CSV_FILE)
        return

    print("AWS CUR DATASET INSPECTION")
    print("=" * 40)

    size_mb = CSV_FILE.stat().st_size / (1024 * 1024)
    print(f"File name: {CSV_FILE.name}")
    print(f"File size: {size_mb:.2f} MB")

    with CSV_FILE.open(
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

        reader = csv.reader(file, delimiter=delimiter)

        headers = next(reader, None)

        if not headers:
            print("ERROR: CSV headers are missing.")
            return

        headers = [header.strip() for header in headers]

        print(f"\nDelimiter: {repr(delimiter)}")
        print(f"Total columns: {len(headers)}")

        print("\nCOLUMN NAMES:")
        for header in headers:
            print("-", header)

        row_count = 0

        for row in reader:
            if row:
                row_count += 1

    print(f"\nTotal data rows: {row_count}")
    print("\nInspection completed successfully.")


if __name__ == "__main__":
    inspect_csv()
from decimal import Decimal, InvalidOperation
from datetime import datetime

print("\nAWS CUR DATA FORMAT INSPECTION")
print("=" * 50)

sample_count = 0

with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        if sample_count < 5:
            print("\nRecord:", sample_count + 1)

            print("Usage start date:", row.get("line_item_usage_start_date"))
            print("Usage end date:", row.get("line_item_usage_end_date"))
            print("Usage amount:", row.get("line_item_usage_amount"))
            print("Unblended cost:", row.get("line_item_unblended_cost"))
            print("Currency:", row.get("line_item_currency_code"))

            sample_count += 1
        else:
            break