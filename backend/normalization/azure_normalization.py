
from pathlib import Path
import duckdb

project_dir = Path(__file__).resolve().parents[2]

input_file = project_dir / "data" / "raw" / "azure" / "EA-Cost-Actual.csv"
output_dir = project_dir / "data" / "processed" / "azure"
output_file = output_dir / "azure_costs_focus.parquet"
database_file = project_dir / "data" / "finops.duckdb"

output_dir.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(str(database_file))

con.execute(f"""
CREATE OR REPLACE TABLE azure_costs_focus AS

SELECT
    'Azure' AS ProviderName,
    CAST(BillingAccountId AS VARCHAR) AS BillingAccountId,
    BillingCurrencyCode AS BillingCurrency,

    try_strptime(BillingPeriodStartDate, '%m/%d/%Y')
        AS BillingPeriodStart,

    try_strptime(BillingPeriodEndDate, '%m/%d/%Y')
        AS BillingPeriodEnd,

    ChargeType AS ChargeCategory,

    COALESCE(
        NULLIF(TRIM(MeterName), ''),
        NULLIF(TRIM(ProductName), '')
    ) AS ChargeDescription,

    try_strptime(Date, '%m/%d/%Y') AS ChargePeriodStart,
    try_strptime(Date, '%m/%d/%Y') AS ChargePeriodEnd,

    TRY_CAST(CostInBillingCurrency AS DOUBLE) AS BilledCost,

    TRY_CAST(CostInBillingCurrency AS DOUBLE) AS EffectiveCost,

    NULL::DOUBLE AS ListCost,
    NULL::VARCHAR AS InvoiceIssuer,

    TRY_CAST(Quantity AS DOUBLE) AS PricingQuantity,
    UnitOfMeasure AS PricingUnit,

    'Microsoft Azure' AS ProviderName_Source,
    PublisherName AS Publisher,

    ConsumedService AS ServiceName,
    ServiceFamily AS ServiceCategory,

    SubscriptionId AS SubAccountId,
    ResourceId,
    ResourceLocation AS RegionId,

    MeterId AS SkuId,
    PartNumber AS SkuPriceId,
    AvailabilityZone,

    CASE
        WHEN PricingModel = 'Reservation' THEN ReservationId
        WHEN PricingModel = 'SavingsPlan' THEN benefitId
        ELSE NULL
    END AS CommitmentDiscountId,

    NULL::VARCHAR AS CommitmentDiscountStatus,

    PricingModel

FROM read_csv(
    '{input_file.as_posix()}',
    header = true,
    all_varchar = true,
    sample_size = -1
)
""")

con.execute(f"""
COPY azure_costs_focus
TO '{output_file.as_posix()}'
(FORMAT PARQUET, COMPRESSION ZSTD)
""")

result = con.execute("""
SELECT
    COUNT(*) AS total_records,
    SUM(BilledCost) AS total_billed_cost,
    SUM(EffectiveCost) AS total_effective_cost,
    COUNT(*) FILTER (WHERE ChargePeriodStart IS NULL)
        AS missing_usage_dates,
    COUNT(*) FILTER (WHERE ServiceName IS NULL)
        AS missing_service_names
FROM azure_costs_focus
""").fetchdf()

print("\nAZURE NORMALIZATION RESULTS")
print("---------------------------")
print(result.to_string(index=False))

print("\nPARQUET FILE CREATED:")
print(output_file)

print("\nNORMALIZED TABLE COLUMNS:")
print(con.execute("DESCRIBE azure_costs_focus").fetchdf().to_string(index=False))

con.close()
