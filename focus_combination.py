import ast
import json
import math
import re

from pathlib import Path
from datetime import datetime, timezone

import duckdb
import pandas as pd


# ============================================================
# FINOPSFLOW - CONSOLIDATED AZURE FOCUS PIPELINE
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

SOURCE_DIR = ROOT / "data/azure/dataset-examples"

if not SOURCE_DIR.exists():
    SOURCE_DIR = ROOT / "data/data/azure/dataset-examples"

LOOKUP_DIR = ROOT / "data/azure/lookups"

OUTPUT_DIR = ROOT / "data/processed/azure"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ACTUAL_FILE = SOURCE_DIR / "EA-Cost-Actual.csv"
AMORTIZED_FILE = SOURCE_DIR / "EA-Cost-Amortized.csv"

FINAL_FILE = OUTPUT_DIR / "azure_focus_final.parquet"

REPORT_FILE = (
    OUTPUT_DIR / "azure_focus_final_validation_report.txt"
)

EXPECTED_RECORDS = 135272
EXPECTED_BILLED = 35445.859030004576
EXPECTED_EFFECTIVE = 36040.596124704825

TOLERANCE = 0.0001

report = []
issues = []


# ============================================================
# HELPERS
# ============================================================

def log(message=""):
    text = str(message)
    print(text, flush=True)
    report.append(text)


def review(field, reason, count=None):
    issues.append((field, reason, count))


def verify(condition, message):
    if not condition:
        raise ValueError(message)


def clean(series):
    value = series.astype("string").str.strip()
    return value.mask(value.eq(""))


def numeric(series):
    return pd.to_numeric(series, errors="coerce")


def source_col(frame, name):
    if name in frame.columns:
        return clean(frame[name])

    return pd.Series(
        pd.NA,
        index=frame.index,
        dtype="string"
    )


def load_lookup(filename, required_columns):
    path = LOOKUP_DIR / filename

    if not path.exists():
        review(
            filename,
            "Official lookup file is unavailable."
        )
        return None

    frame = pd.read_csv(
        path,
        dtype="string",
        low_memory=False
    )

    frame.columns = frame.columns.str.strip()

    missing = [
        col for col in required_columns
        if col not in frame.columns
    ]

    if missing:
        review(
            filename,
            f"Lookup missing columns: {missing}"
        )
        return None

    log(f"Loaded lookup: {filename}")

    return frame


def lookup_map(
    source_values,
    lookup,
    key_column,
    value_column
):
    keys = clean(lookup[key_column]).str.lower()

    values = clean(lookup[value_column])

    mapping = pd.Series(
        values.to_numpy(),
        index=keys.to_numpy()
    )

    mapping = mapping[
        ~mapping.index.isna()
    ]

    mapping = mapping[
        ~mapping.index.duplicated(keep="first")
    ]

    return (
        clean(source_values)
        .str.lower()
        .map(mapping)
    )


def parse_tags(value):

    if pd.isna(value):
        return None

    text = str(value).strip()

    if not text:
        return None

    if text.lower() in ["null", "none", "nan"]:
        return None

    # JSON dictionary
    try:
        parsed = json.loads(text)

        if isinstance(parsed, dict):
            return json.dumps(
                parsed,
                ensure_ascii=False
            )

    except (ValueError, TypeError):
        pass

    # Python dictionary representation
    try:
        parsed = ast.literal_eval(text)

        if isinstance(parsed, dict):
            return json.dumps(
                parsed,
                ensure_ascii=False
            )

    except (ValueError, SyntaxError, TypeError):
        pass

    # Common key=value or key:value pairs separated by ;
    if ";" in text:

        result = {}

        for part in text.split(";"):

            part = part.strip()

            if not part:
                continue

            if "=" in part:
                key, value = part.split("=", 1)

            elif ":" in part:
                key, value = part.split(":", 1)

            else:
                return None

            key = key.strip().strip("\"'")
            value = value.strip().strip("\"'")

            if not key:
                return None

            result[key] = value

        if result:
            return json.dumps(
                result,
                ensure_ascii=False
            )

    return None


def extract_resource_type(resource_id):

    if pd.isna(resource_id):
        return None

    text = str(resource_id).strip().lower()

    if not text:
        return None

    parts = [
        part for part in text.split("/")
        if part
    ]

    if "providers" not in parts:
        return None

    index = parts.index("providers")

    if index + 2 >= len(parts):
        return None

    namespace = parts[index + 1]

    resource_types = parts[index + 2::2]

    if not resource_types:
        return None

    return namespace + "/" + "/".join(resource_types)


# ============================================================
# STEP 1: READ ORIGINAL DATA
# ============================================================

log("\n==========================================")
log("FINOPSFLOW AZURE FOCUS FINAL PIPELINE")
log("==========================================")

for file in [ACTUAL_FILE, AMORTIZED_FILE]:
    if not file.exists():
        raise FileNotFoundError(file)

actual = pd.read_csv(
    ACTUAL_FILE,
    dtype="string",
    low_memory=False
)

amortized = pd.read_csv(
    AMORTIZED_FILE,
    dtype="string",
    low_memory=False
)

actual.columns = actual.columns.str.strip()
amortized.columns = amortized.columns.str.strip()

eligible = actual.loc[
    actual["ChargeType"].isin(["Purchase", "Refund"])
    &
    actual["PricingModel"].isin([
        "Reservation",
        "SavingsPlan"
    ])
].copy()

combined = pd.concat(
    [amortized, eligible],
    ignore_index=True
)

log("\n=== SOURCE DATA ===")

log(f"Actual Records: {len(actual)}")
log(f"Amortized Records: {len(amortized)}")
log(f"Eligible Purchases: {len(eligible)}")
log(f"Combined Records: {len(combined)}")

verify(
    len(combined) == EXPECTED_RECORDS,
    "Combined record count mismatch."
)

source_duplicates = int(
    combined.duplicated().sum()
)

log(f"Exact Source Duplicates: {source_duplicates}")

if source_duplicates:
    review(
        "Source duplicates",
        "Exact source duplicates require investigation.",
        source_duplicates
    )


# ============================================================
# STEP 2: COST CALCULATIONS
# ============================================================

log("\n=== COST CALCULATION ===")

charge = source_col(combined, "ChargeType")
pricing = source_col(combined, "PricingModel")

source_cost = numeric(
    combined["CostInBillingCurrency"]
)

verify(
    source_cost.notna().all(),
    "Missing source cost values."
)

verify(
    source_cost.map(
        lambda x: math.isfinite(float(x))
    ).all(),
    "Non-finite source costs."
)

commitment_usage = (
    charge.eq("Usage")
    &
    pricing.isin(["Reservation", "SavingsPlan"])
)

unused_commitment = charge.isin([
    "UnusedReservation",
    "UnusedSavingsPlan"
])

commitment_purchase = (
    charge.isin(["Purchase", "Refund"])
    &
    pricing.isin(["Reservation", "SavingsPlan"])
)

billed = source_cost.copy()

billed.loc[
    commitment_usage | unused_commitment
] = 0

effective = source_cost.copy()

effective.loc[
    commitment_purchase
] = 0

billed_total = float(billed.sum())
effective_total = float(effective.sum())

verify(
    abs(billed_total - EXPECTED_BILLED) <= TOLERANCE,
    "BilledCost reconciliation failed."
)

verify(
    abs(effective_total - EXPECTED_EFFECTIVE)
    <= TOLERANCE,
    "EffectiveCost reconciliation failed."
)

log(f"BilledCost: {billed_total}")
log(f"EffectiveCost: {effective_total}")

log("Cost Reconciliation: PASSED")

review(
    "BilledCost",
    "Unused-commitment adjustment requires "
    "invoice-level verification."
)


# ============================================================
# STEP 3: CREATE NORMALIZED DATASET
# ============================================================

log("\n=== FOCUS MAPPING ===")

df = pd.DataFrame(index=combined.index)

df["BillingAccountId"] = source_col(
    combined, "BillingAccountId"
)

df["BillingAccountName"] = source_col(
    combined, "BillingAccountName"
)

df["SubAccountId"] = source_col(
    combined, "SubscriptionId"
)

df["SubAccountName"] = source_col(
    combined, "SubscriptionName"
)

df["BillingCurrency"] = source_col(
    combined, "BillingCurrencyCode"
).str.upper()

df["ProviderName"] = "Microsoft"

df["PublisherName"] = source_col(
    combined, "PublisherName"
)

df["BilledCost"] = billed
df["EffectiveCost"] = effective

for target, original in {
    "BillingPeriodStart": "BillingPeriodStartDate",
    "BillingPeriodEnd": "BillingPeriodEndDate",
    "ChargePeriodStart": "Date"
}.items():

    df[target] = pd.to_datetime(
        combined[original],
        errors="coerce",
        utc=True
    )

# Avoid the earlier timedelta deprecation warning.
day = pd.Timedelta(
    1,
    unit="D"
)

df["BillingPeriodEnd"] = (
    df["BillingPeriodEnd"] + day
)

df["ChargePeriodEnd"] = (
    df["ChargePeriodStart"] + day
)

df["ResourceId"] = source_col(
    combined, "ResourceId"
)

df["ResourceName"] = source_col(
    combined, "ResourceName"
)

df["RegionName"] = source_col(
    combined, "ResourceLocation"
)

charge_mapping = {
    "Usage": "Usage",
    "Purchase": "Purchase",
    "Refund": "Purchase",
    "Credit": "Credit",
    "Tax": "Tax",
    "UnusedReservation": "Usage",
    "UnusedSavingsPlan": "Usage",
    "RoundingAdjustment": "Adjustment"
}

df["ChargeCategory"] = charge.map(
    charge_mapping
).fillna("Adjustment")

df["ChargeClass"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

df.loc[
    charge.eq("Refund"),
    "ChargeClass"
] = "Correction"

df["ChargeDescription"] = source_col(
    combined, "ProductName"
)

df["ChargeFrequency"] = source_col(
    combined, "Frequency"
).map({
    "OneTime": "One-Time",
    "Recurring": "Recurring",
    "UsageBased": "Usage-Based"
}).fillna("Other")

df["PricingCategory"] = pricing.map({
    "OnDemand": "Standard",
    "Spot": "Dynamic",
    "Reservation": "Committed",
    "SavingsPlan": "Committed"
})

df["ConsumedQuantity"] = numeric(
    combined["Quantity"]
)

df["ConsumedUnit"] = source_col(
    combined, "UnitOfMeasure"
)

non_usage = ~charge.eq("Usage")

df.loc[
    non_usage,
    ["ConsumedQuantity", "ConsumedUnit"]
] = pd.NA


# ============================================================
# STEP 4: COMMITMENT DISCOUNTS
# ============================================================

benefit = source_col(
    combined, "benefitId"
)

benefit_lower = benefit.str.lower()

reservation = benefit_lower.str.contains(
    "/microsoft.capacity/",
    regex=False,
    na=False
)

savings = benefit_lower.str.contains(
    "/microsoft.billingbenefits/",
    regex=False,
    na=False
)

df["CommitmentDiscountId"] = benefit

df["CommitmentDiscountName"] = source_col(
    combined, "benefitName"
)

df["CommitmentDiscountCategory"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

df["CommitmentDiscountType"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

df.loc[
    reservation,
    "CommitmentDiscountCategory"
] = "Usage"

df.loc[
    savings,
    "CommitmentDiscountCategory"
] = "Spend"

df.loc[
    reservation,
    "CommitmentDiscountType"
] = "Reservation"

df.loc[
    savings,
    "CommitmentDiscountType"
] = "Savings Plan"

df["CommitmentDiscountStatus"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

has_benefit = benefit.notna()

df.loc[
    has_benefit & charge.eq("Usage"),
    "CommitmentDiscountStatus"
] = "Used"

df.loc[
    has_benefit & unused_commitment,
    "CommitmentDiscountStatus"
] = "Unused"


# ============================================================
# STEP 5: PRICING LOOKUP
# ============================================================

log("\n=== PRICING LOOKUP ===")

df["ContractedUnitPrice"] = numeric(
    combined["UnitPrice"]
)

df["ListUnitPrice"] = numeric(
    combined["PayGPrice"]
)

quantity = numeric(
    combined["Quantity"]
)

units = source_col(
    combined, "UnitOfMeasure"
)

pricing_lookup = load_lookup(
    "PricingUnits.csv",
    [
        "UnitOfMeasure",
        "PricingBlockSize",
        "DistinctUnits"
    ]
)

df["PricingQuantity"] = float("nan")

df["PricingUnit"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

df["ContractedCost"] = float("nan")
df["ListCost"] = float("nan")

if pricing_lookup is not None:

    block = numeric(
        lookup_map(
            units,
            pricing_lookup,
            "UnitOfMeasure",
            "PricingBlockSize"
        )
    )

    distinct = lookup_map(
        units,
        pricing_lookup,
        "UnitOfMeasure",
        "DistinctUnits"
    )

    valid_block = block.notna() & block.gt(0)

    df.loc[
        valid_block,
        "PricingQuantity"
    ] = quantity.loc[valid_block] / block.loc[valid_block]

    df["PricingUnit"] = distinct

    df["ContractedCost"] = (
        df["ContractedUnitPrice"]
        * df["PricingQuantity"]
    )

    df["ListCost"] = (
        df["ListUnitPrice"]
        * df["PricingQuantity"]
    )

    unmatched = int(
        (
            quantity.notna()
            & ~valid_block
        ).sum()
    )

    if unmatched:
        review(
            "Pricing units",
            "Some source units were not matched.",
            unmatched
        )

else:

    review(
        "Pricing calculations",
        "PricingUnits.csv is required for "
        "verified block-size calculations."
    )


# ============================================================
# STEP 6: REGION LOOKUP
# ============================================================

log("\n=== REGION LOOKUP ===")

regions = load_lookup(
    "Regions.csv",
    [
        "OriginalValue",
        "RegionId",
        "RegionName"
    ]
)

df["RegionId"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

if regions is not None:

    df["RegionId"] = lookup_map(
        df["RegionName"],
        regions,
        "OriginalValue",
        "RegionId"
    )

    normalized_name = lookup_map(
        df["RegionName"],
        regions,
        "OriginalValue",
        "RegionName"
    )

    df["RegionName"] = normalized_name.fillna(
        df["RegionName"]
    )

    missing = int(
        df["RegionId"].isna().sum()
    )

    if missing:
        review(
            "RegionId",
            "Some region values were not mapped.",
            missing
        )


# ============================================================
# STEP 7: RESOURCE TYPE
# ============================================================

log("\n=== RESOURCE TYPE LOOKUP ===")

resource_types = load_lookup(
    "ResourceTypes.csv",
    [
        "ResourceType",
        "SingularDisplayName"
    ]
)

raw_type = df["ResourceId"].map(
    extract_resource_type
).astype("string")

df["ResourceType"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

if resource_types is not None:

    df["ResourceType"] = lookup_map(
        raw_type,
        resource_types,
        "ResourceType",
        "SingularDisplayName"
    )

    missing = int(
        (
            raw_type.notna()
            & df["ResourceType"].isna()
        ).sum()
    )

    if missing:
        review(
            "ResourceType",
            "Unmapped resource types.",
            missing
        )

df["x_SourceResourceType"] = raw_type


# ============================================================
# STEP 8: SERVICE LOOKUP
# ============================================================

log("\n=== SERVICE LOOKUP ===")

services = load_lookup(
    "Services.csv",
    [
        "ConsumedService",
        "ResourceType",
        "ServiceName",
        "ServiceCategory"
    ]
)

df["ServiceName"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

df["ServiceCategory"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

if services is not None:

    service_lookup = services.copy()

    service_lookup["_key"] = (
        clean(service_lookup["ConsumedService"])
        .str.lower()
        .fillna("")
        + "|"
        + clean(service_lookup["ResourceType"])
        .str.lower()
        .fillna("")
    )

    service_lookup = service_lookup.drop_duplicates(
        "_key"
    )

    key = (
        source_col(combined, "ConsumedService")
        .str.lower()
        .fillna("")
        + "|"
        + raw_type.str.lower().fillna("")
    )

    service_name_map = dict(
        zip(
            service_lookup["_key"],
            service_lookup["ServiceName"]
        )
    )

    category_map = dict(
        zip(
            service_lookup["_key"],
            service_lookup["ServiceCategory"]
        )
    )

    df["ServiceName"] = key.map(
        service_name_map
    ).astype("string")

    df["ServiceCategory"] = key.map(
        category_map
    ).astype("string")

    missing = int(
        df["ServiceName"].isna().sum()
    )

    if missing:
        review(
            "Service mapping",
            "Some services were not matched.",
            missing
        )


# ============================================================
# STEP 9: SKU AND INVOICE INFORMATION
# ============================================================

log("\n=== SKU AND INVOICE REVIEW ===")

df["SkuId"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

df["SkuPriceId"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

df["InvoiceIssuer"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="string"
)

df["x_SourceMeterId"] = source_col(
    combined, "MeterId"
)

df["x_SourceMeterName"] = source_col(
    combined, "MeterName"
)

df["x_SourceProductName"] = source_col(
    combined, "ProductName"
)

df["x_SourceChargeType"] = charge
df["x_SourcePricingModel"] = pricing

review(
    "SkuId",
    "EA source does not provide a verified ProductId."
)

review(
    "SkuPriceId",
    "No verified SKU price identifier is available."
)

review(
    "InvoiceIssuer",
    "Actual invoicing entity must be confirmed."
)


# ============================================================
# STEP 10: TAGS
# ============================================================

log("\n=== TAG NORMALIZATION ===")

raw_tags = source_col(
    combined, "Tags"
)

df["Tags"] = raw_tags.map(
    parse_tags
).astype("string")

df["x_SourceTags"] = raw_tags

unparsed_tags = int(
    (
        raw_tags.notna()
        & df["Tags"].isna()
    ).sum()
)

log(f"Unparsed Nonempty Tags: {unparsed_tags}")

if unparsed_tags:
    review(
        "Tags",
        "Some tag formats could not be safely parsed.",
        unparsed_tags
    )


# ============================================================
# STEP 11: VALIDATION
# ============================================================

log("\n=== FINAL VALIDATION ===")

verify(
    len(df) == EXPECTED_RECORDS,
    "Record count changed."
)

critical = [
    "BillingAccountId",
    "BillingCurrency",
    "BilledCost",
    "EffectiveCost",
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "ChargeCategory",
    "ProviderName"
]

critical_missing = int(
    df[critical].isna().sum().sum()
)

verify(
    critical_missing == 0,
    "Critical fields contain null values."
)

invalid_billing = int(
    (
        df["BillingPeriodEnd"]
        <= df["BillingPeriodStart"]
    ).sum()
)

invalid_charge = int(
    (
        df["ChargePeriodEnd"]
        <= df["ChargePeriodStart"]
    ).sum()
)

verify(
    invalid_billing == 0,
    "Invalid billing periods."
)

verify(
    invalid_charge == 0,
    "Invalid charge periods."
)

final_billed = float(df["BilledCost"].sum())
final_effective = float(df["EffectiveCost"].sum())

verify(
    abs(final_billed - EXPECTED_BILLED)
    <= TOLERANCE,
    "BilledCost mismatch."
)

verify(
    abs(final_effective - EXPECTED_EFFECTIVE)
    <= TOLERANCE,
    "EffectiveCost mismatch."
)

log(f"Records: {len(df)}")
log(f"Columns: {len(df.columns)}")
log(f"BilledCost: {final_billed}")
log(f"EffectiveCost: {final_effective}")

log("Core Validation: PASSED")


# ============================================================
# STEP 12: EXPORT PARQUET
# ============================================================

log("\n=== EXPORTING FINAL PARQUET ===")

con = duckdb.connect(database=":memory:")

try:

    con.register(
        "focus_data",
        df
    )

    path = str(
        FINAL_FILE.resolve()
    ).replace("'", "''")

    con.execute(
        f"""
        COPY (
            SELECT *
            FROM focus_data
        )
        TO '{path}'
        (FORMAT PARQUET)
        """
    )

    result = con.execute(
        """
        SELECT
            COUNT(*),
            SUM(BilledCost),
            SUM(EffectiveCost)
        FROM read_parquet(?)
        """,
        [str(FINAL_FILE)]
    ).fetchone()

    verify(
        int(result[0]) == EXPECTED_RECORDS,
        "Parquet record count mismatch."
    )

    verify(
        abs(float(result[1]) - EXPECTED_BILLED)
        <= TOLERANCE,
        "Parquet BilledCost mismatch."
    )

    verify(
        abs(float(result[2]) - EXPECTED_EFFECTIVE)
        <= TOLERANCE,
        "Parquet EffectiveCost mismatch."
    )

    log("DuckDB Verification: PASSED")

finally:
    con.close()


# ============================================================
# STEP 13: FINAL REPORT
# ============================================================

log("\n==========================================")
log("FINOPSFLOW AZURE FINAL SUMMARY")
log("==========================================")

log(f"Records: {len(df)}")
log(f"Columns: {len(df.columns)}")

log(f"Source Duplicates: {source_duplicates}")
log(f"BilledCost: {final_billed}")
log(f"EffectiveCost: {final_effective}")

log("BilledCost Validation: PASSED")
log("EffectiveCost Validation: PASSED")
log("DuckDB Validation: PASSED")

log("\n=== REMAINING REVIEW ITEMS ===")

for field, reason, count in issues:

    if count is None:
        log(f"{field}: {reason}")

    else:
        log(f"{field}: {reason} ({count})")

log(f"\nReview Items: {len(issues)}")

log(
    "Full FOCUS 1.0 Compliance: NOT VERIFIED"
)

log("\nFinal Files:")

log(FINAL_FILE)
log(REPORT_FILE)

log("\nAZURE FOCUS PIPELINE COMPLETED")

REPORT_FILE.write_text(
    "\n".join(report) + "\n",
    encoding="utf-8"
)