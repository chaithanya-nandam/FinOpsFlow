
import csv
import os

file_path = "data/raw/aws/aws_cur_sample.csv"

if not os.path.exists(file_path):
    print("AWS CSV file not found.")
    print("Please place the sample CSV inside data/raw/aws/")
else:
    size_bytes = os.path.getsize(file_path)
    print("AWS CUR DATASET INSPECTION")
    print("File size:", round(size_bytes / (1024 * 1024), 2), "MB")

    with open(file_path, "r", encoding="utf-8-sig",
              errors="replace", newline="") as file:

        sample = file.read(8192)
        file.seek(0)

        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = ","

        reader = csv.reader(file, delimiter=delimiter)
        headers = next(reader, None)

        if not headers:
            print("CSV file is empty.")
        else:
            print("Delimiter:", repr(delimiter))
            print("Total columns:", len(headers))

            print("\nCOLUMN NAMES")
            for column in headers:
                print(column)

            row_count = 0
            malformed_rows = 0

            print("\nFIRST 5 ROWS")

            for row in reader:
                row_count += 1

                if len(row) != len(headers):
                    malformed_rows += 1

                if row_count <= 5:
                    print(row)

            print("\nDATASET SUMMARY")
            print("Total data rows:", row_count)
            print("Malformed rows:", malformed_rows)
            print("Inspection completed.")
