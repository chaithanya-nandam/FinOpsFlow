import pandas as pd
from pathlib import Path

dates = pd.date_range(
    start="2024-06-01",
    end="2024-06-30",
    freq="D"
)

dau = [
    1200 + (i * 25) + ((i % 5) * 40)
    for i in range(len(dates))
]

df = pd.DataFrame({
    "activity_date": dates,
    "daily_active_users": dau
})

output_path = Path("data/processed/dau/dau_data.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output_path, index=False)

print("DAU dataset created successfully!")
print(df.head())
print("\nTotal records:", len(df))
print("Average DAU:", round(df["daily_active_users"].mean(), 2))
print("Saved to:", output_path)
