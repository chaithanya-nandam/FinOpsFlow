
import csv
import random
from pathlib import Path
from datetime import date, timedelta

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_FILE = PROJECT_ROOT / "data" / "csv" / "cloud_costs_large.csv"

random.seed(42)

providers = {
    "AWS": ["EC2", "S3", "Lambda", "RDS"],
    "Azure": ["Virtual Machines", "Storage", "Functions", "SQL Database"],
    "GCP": ["Compute Engine", "Cloud Storage", "Cloud Functions", "BigQuery"]
}

start_date = date(2026, 1, 1)
number_of_records = 100000

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "id",
        "cloud_provider",
        "service_name",
        "cost",
        "usage_date"
    ])

    for i in range(1, number_of_records + 1):
        provider = random.choice(list(providers.keys()))
        service = random.choice(providers[provider])
        cost = round(random.uniform(5, 500), 2)
        usage_date = start_date + timedelta(days=random.randint(0, 364))

        writer.writerow([
            i,
            provider,
            service,
            cost,
            usage_date
        ])

print("Large dataset created successfully!")
print("Number of records:", number_of_records)
print("Output file:", OUTPUT_FILE)
