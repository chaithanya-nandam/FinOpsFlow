
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "finops.duckdb"


def create_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(DB_PATH))
    return connection


def test_connection():
    connection = create_connection()

    result = connection.execute(
        "SELECT version()"
    ).fetchone()

    print("DuckDB connection successful!")
    print("DuckDB Version:", result[0])
    print("Database Location:", DB_PATH)

    connection.close()


def create_tables():
    connection = create_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS cloud_costs (
            id INTEGER,
            cloud_provider VARCHAR,
            service_name VARCHAR,
            cost DOUBLE,
            usage_date DATE
        )
    """)

    print("Cloud costs table created successfully!")

    connection.close()


if __name__ == "__main__":
    test_connection()
    create_tables()

