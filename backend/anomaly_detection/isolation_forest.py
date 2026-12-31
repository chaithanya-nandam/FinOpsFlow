
import duckdb
import pandas as pd
from sklearn.ensemble import IsolationForest

DB_PATH = "data/finops.duckdb"

# Step 1: Load daily cloud cost data
con = duckdb.connect(DB_PATH, read_only=True)

df = con.execute("""
    SELECT
        ProviderName,
        usage_date,
        total_billed_cost,
        total_effective_cost,
        record_count
    FROM fct_daily_cloud_costs
    ORDER BY ProviderName, usage_date
""").fetchdf()

con.close()

# Step 2: Detect anomalies separately for each provider
results = []

for provider in df["ProviderName"].unique():

    provider_df = df[df["ProviderName"] == provider].copy()

    features = provider_df[
        [
            "total_billed_cost",
            "total_effective_cost",
            "record_count"
        ]
    ]

    model = IsolationForest(
        n_estimators=100,
        contamination=0.10,
        random_state=42
    )

    provider_df["prediction"] = model.fit_predict(features)

    provider_df["anomaly_status"] = provider_df["prediction"].map({
        1: "Normal",
        -1: "Anomaly"
    })

    results.append(provider_df)

# Step 3: Combine provider results
final_df = pd.concat(results, ignore_index=True)

final_df = final_df.sort_values(
    ["ProviderName", "usage_date"]
)

# Step 4: Display all detection results
print("\nISOLATION FOREST ANOMALY DETECTION")

print(final_df[
    [
        "ProviderName",
        "usage_date",
        "total_billed_cost",
        "total_effective_cost",
        "record_count",
        "anomaly_status"
    ]
].to_string(index=False))

# Step 5: Display detected anomalies
anomalies = final_df[
    final_df["anomaly_status"] == "Anomaly"
]

print("\nANOMALIES DETECTED")

print(anomalies[
    [
        "ProviderName",
        "usage_date",
        "total_billed_cost",
        "anomaly_status"
    ]
].to_string(index=False))

# Step 6: Save results to CSV
output_path = "data/isolation_forest_anomalies.csv"

final_df.to_csv(output_path, index=False)

print(f"\nResults saved to: {output_path}")

# Step 7: Save results into DuckDB
db_con = duckdb.connect(DB_PATH)

db_con.register("anomaly_results_df", final_df)

db_con.execute("""
    CREATE OR REPLACE TABLE isolation_forest_anomalies AS
    SELECT
        ProviderName,
        usage_date,
        total_billed_cost,
        total_effective_cost,
        record_count,
        prediction,
        anomaly_status
    FROM anomaly_results_df
""")

db_con.close()

print("\nAnomaly results saved to DuckDB successfully!")

# Step 8: Display summary
print("\nANOMALY SUMMARY")

print(final_df.groupby(
    ["ProviderName", "anomaly_status"]
).size().to_string())

print("\nTotal records:", len(final_df))
print("Total anomalies:", len(anomalies))
print("Total normal records:", len(final_df) - len(anomalies))
