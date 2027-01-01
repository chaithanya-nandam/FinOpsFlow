"""
FINOPSFLOW - WEEK 3 DAY 2 AND DAY 3

Day 2: Azure Cost Analytics
Day 3: Azure Cost Allocation and Commitment Analysis
"""

from pathlib import Path
import math
import duckdb
import pandas as pd


# =====================================================
# CONFIGURATION
# =====================================================

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data" / "processed" / "azure"
DATA_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = DATA_DIR / "azure_focus_final.parquet"

ANALYTICS_FILE = DATA_DIR / "azure_week3_day2_analytics.csv"
ALLOCATION_FILE = DATA_DIR / "azure_week3_day3_allocation.csv"
COMMITMENT_FILE = DATA_DIR / "azure_week3_day3_commitments.csv"
REPORT_FILE = DATA_DIR / "azure_week3_day2_day3_report.txt"

EXPECTED_RECORDS = 135272
EXPECTED_BILLED = 35445.859030004576
EXPECTED_EFFECTIVE = 36040.596124704825

TOLERANCE = 0.0001
TOP_N = 10

report_lines = []


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def log(message=""):
    text = str(message)
    print(text, flush=True)
    report_lines.append(text)


def verify(condition, message):
    if not condition:
        raise ValueError(message)


def clean_labels(series, fallback):
    values = series.astype("string").str.strip()
    return values.fillna(fallback).replace("", fallback)


def aggregate_costs(frame, column):
    result = (
        frame.groupby(column, dropna=False)
        .agg(
            Records=("EffectiveCost", "size"),
            BilledCost=("BilledCost", "sum"),
            EffectiveCost=("EffectiveCost", "sum")
        )
        .reset_index()
    )

    return result.sort_values(
        "EffectiveCost",
        ascending=False
    )


def display_table(title, frame, limit=10):
    log(f"\n=== {title} ===")

    if frame.empty:
        log("No records found.")
    else:
        log(frame.head(limit).to_string(index=False))


# =====================================================
# STEP 1: LOAD DATASET
# =====================================================

log("\n==========================================")
log("FINOPSFLOW WEEK 3 DAY 2 AND DAY 3")
log("AZURE ANALYTICS AND COST ALLOCATION")
log("==========================================")

verify(
    INPUT_FILE.exists(),
    f"Input file not found: {INPUT_FILE}"
)

con = duckdb.connect(database=":memory:")

try:
    df = con.execute(
        "SELECT * FROM read_parquet(?)",
        [str(INPUT_FILE)]
    ).fetchdf()
finally:
    con.close()

log("\n=== DATASET INFORMATION ===")
log(f"Records: {len(df)}")
log(f"Columns: {len(df.columns)}")

verify(
    len(df) == EXPECTED_RECORDS,
    "Azure record count mismatch."
)


# =====================================================
# STEP 2: VALIDATE REQUIRED COLUMNS
# =====================================================

required_columns = [
    "BilledCost",
    "EffectiveCost",
    "ChargePeriodStart",
    "ResourceId",
    "SubAccountId",
    "RegionName",
    "ChargeCategory",
    "PricingCategory",
    "CommitmentDiscountStatus"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

verify(
    not missing_columns,
    f"Missing columns: {missing_columns}"
)


# =====================================================
# STEP 3: COST VALIDATION
# =====================================================

log("\n=== COST VALIDATION ===")

for column in ["BilledCost", "EffectiveCost"]:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    verify(
        df[column].notna().all(),
        f"Missing values in {column}"
    )

    verify(
        df[column].map(
            lambda value: math.isfinite(float(value))
        ).all(),
        f"Invalid values in {column}"
    )

billed_total = float(df["BilledCost"].sum())
effective_total = float(df["EffectiveCost"].sum())

billed_difference = abs(billed_total - EXPECTED_BILLED)
effective_difference = abs(effective_total - EXPECTED_EFFECTIVE)

log(f"BilledCost: {billed_total}")
log(f"EffectiveCost: {effective_total}")
log(f"BilledCost Difference: {billed_difference}")
log(f"EffectiveCost Difference: {effective_difference}")

verify(
    billed_difference <= TOLERANCE,
    "BilledCost reconciliation failed."
)

verify(
    effective_difference <= TOLERANCE,
    "EffectiveCost reconciliation failed."
)

log("Cost Validation: PASSED")


# =====================================================
# STEP 4: PREPARE ANALYTICS FIELDS
# =====================================================

log("\n=== PREPARING ANALYTICS FIELDS ===")

if "ServiceName" in df.columns:
    service = clean_labels(df["ServiceName"], "")
else:
    service = pd.Series(
        "",
        index=df.index,
        dtype="string"
    )

if "x_SourceProductName" in df.columns:
    product = clean_labels(
        df["x_SourceProductName"],
        "Unknown Product"
    )
else:
    product = pd.Series(
        "Unknown Product",
        index=df.index,
        dtype="string"
    )

df["AnalysisService"] = service.mask(
    service.eq(""),
    product
)

df["AnalysisResource"] = clean_labels(
    df["ResourceId"],
    "Unassigned Resource"
)

df["AnalysisSubscription"] = clean_labels(
    df["SubAccountId"],
    "Unassigned Subscription"
)

df["AnalysisRegion"] = clean_labels(
    df["RegionName"],
    "Unknown Region"
)

df["AnalysisDate"] = pd.to_datetime(
    df["ChargePeriodStart"],
    errors="coerce",
    utc=True
).dt.strftime("%Y-%m-%d")

verify(
    df["AnalysisDate"].notna().all(),
    "Invalid charge dates."
)

log("Analytics Fields: PREPARED")


# =====================================================
# DAY 2: AZURE COST ANALYTICS
# =====================================================

log("\n==========================================")
log("DAY 2 - AZURE COST ANALYTICS")
log("==========================================")

analytics_results = []

analytics_dimensions = [
    ("Service/Product", "AnalysisService"),
    ("Resource", "AnalysisResource"),
    ("Subscription", "AnalysisSubscription"),
    ("Region", "AnalysisRegion"),
    ("Daily", "AnalysisDate"),
    ("Pricing Category", "PricingCategory"),
    ("Charge Category", "ChargeCategory")
]

for analysis_type, column in analytics_dimensions:
    result = aggregate_costs(df, column)

    display_table(
        f"{analysis_type.upper()} COST ANALYSIS",
        result,
        len(result) if analysis_type == "Daily" else TOP_N
    )

    for _, row in result.iterrows():
        analytics_results.append({
            "AnalysisType": analysis_type,
            "Dimension": str(row[column]),
            "Records": int(row["Records"]),
            "BilledCost": float(row["BilledCost"]),
            "EffectiveCost": float(row["EffectiveCost"])
        })

analytics_df = pd.DataFrame(
    analytics_results,
    columns=[
        "AnalysisType",
        "Dimension",
        "Records",
        "BilledCost",
        "EffectiveCost"
    ]
)

analytics_df.to_csv(
    ANALYTICS_FILE,
    index=False
)

log("\nDay 2 Analytics: COMPLETED")


# =====================================================
# DAY 3: AZURE COST ALLOCATION
# =====================================================

log("\n==========================================")
log("DAY 3 - AZURE COST ALLOCATION")
log("==========================================")

allocation_results = []

allocation_dimensions = [
    ("Subscription", "AnalysisSubscription"),
    ("Resource", "AnalysisResource"),
    ("Service/Product", "AnalysisService"),
    ("Region", "AnalysisRegion")
]

for allocation_type, column in allocation_dimensions:
    result = aggregate_costs(df, column)

    display_table(
        f"{allocation_type.upper()} COST ALLOCATION",
        result
    )

    for _, row in result.iterrows():
        allocation_results.append({
            "AllocationType": allocation_type,
            "AllocationTarget": str(row[column]),
            "Records": int(row["Records"]),
            "AllocatedBilledCost": float(row["BilledCost"]),
            "AllocatedEffectiveCost": float(row["EffectiveCost"])
        })

allocation_df = pd.DataFrame(
    allocation_results,
    columns=[
        "AllocationType",
        "AllocationTarget",
        "Records",
        "AllocatedBilledCost",
        "AllocatedEffectiveCost"
    ]
)

allocation_df.to_csv(
    ALLOCATION_FILE,
    index=False
)


# =====================================================
# STEP 5: ALLOCATION VALIDATION
# =====================================================

log("\n=== ALLOCATION RECONCILIATION ===")

for allocation_type in [
    "Subscription",
    "Resource",
    "Service/Product",
    "Region"
]:
    subset = allocation_df.loc[
        allocation_df["AllocationType"] == allocation_type
    ]

    allocated_billed = float(
        subset["AllocatedBilledCost"].sum()
    )

    allocated_effective = float(
        subset["AllocatedEffectiveCost"].sum()
    )

    passed = (
        abs(allocated_billed - billed_total) <= TOLERANCE
        and
        abs(allocated_effective - effective_total) <= TOLERANCE
    )

    log(
        f"{allocation_type}: "
        f"{'PASSED' if passed else 'FAILED'}"
    )

    verify(
        passed,
        f"{allocation_type} allocation mismatch."
    )


# =====================================================
# STEP 6: COMMITMENT ANALYSIS
# =====================================================

log("\n=== COMMITMENT DISCOUNT ANALYSIS ===")

commitment = df.loc[
    df["CommitmentDiscountStatus"].isin([
        "Used",
        "Unused"
    ])
].copy()

if "CommitmentDiscountType" not in commitment.columns:
    commitment["CommitmentDiscountType"] = pd.NA

commitment["CommitmentDiscountType"] = clean_labels(
    commitment["CommitmentDiscountType"],
    "Unknown Commitment"
)

commitment_summary = (
    commitment.groupby(
        [
            "CommitmentDiscountType",
            "CommitmentDiscountStatus"
        ],
        dropna=False
    )
    .agg(
        Records=("EffectiveCost", "size"),
        BilledCost=("BilledCost", "sum"),
        EffectiveCost=("EffectiveCost", "sum")
    )
    .reset_index()
)

display_table(
    "RESERVATION AND SAVINGS PLAN COSTS",
    commitment_summary,
    len(commitment_summary)
)

commitment_summary.to_csv(
    COMMITMENT_FILE,
    index=False
)

used = commitment.loc[
    commitment["CommitmentDiscountStatus"] == "Used"
]

unused = commitment.loc[
    commitment["CommitmentDiscountStatus"] == "Unused"
]

used_cost = float(used["EffectiveCost"].sum())
unused_cost = float(unused["EffectiveCost"].sum())

log(f"Used Commitment Records: {len(used)}")
log(f"Unused Commitment Records: {len(unused)}")

log(f"Used Commitment EffectiveCost: {used_cost:.6f}")
log(f"Unused Commitment EffectiveCost: {unused_cost:.6f}")

commitment_total = used_cost + unused_cost

if commitment_total > 0:
    unused_share = (
        unused_cost / commitment_total * 100
    )

    log(
        "Unused Share of Commitment EffectiveCost: "
        f"{unused_share:.4f}%"
    )
else:
    log("Unused commitment cost share unavailable.")


# =====================================================
# STEP 7: UNIT COST ANALYSIS
# =====================================================

log("\n=== COST PER CONSUMED UNIT ===")

if (
    "ConsumedQuantity" in df.columns
    and "ConsumedUnit" in df.columns
):
    df["ConsumedQuantity"] = pd.to_numeric(
        df["ConsumedQuantity"],
        errors="coerce"
    )

    valid_usage = df.loc[
        df["ConsumedQuantity"].gt(0)
        & df["ConsumedUnit"].notna()
        & df["ChargeCategory"].eq("Usage")
    ].copy()

    unit_summary = (
        valid_usage.groupby(
            ["AnalysisService", "ConsumedUnit"],
            dropna=False
        )
        .agg(
            UsageQuantity=("ConsumedQuantity", "sum"),
            EffectiveCost=("EffectiveCost", "sum"),
            Records=("EffectiveCost", "size")
        )
        .reset_index()
    )

    unit_summary["CostPerConsumedUnit"] = (
        unit_summary["EffectiveCost"]
        / unit_summary["UsageQuantity"]
    )

    display_table(
        "UNIT COST ANALYSIS",
        unit_summary.sort_values(
            "EffectiveCost",
            ascending=False
        )
    )

    log("Unit Cost Analysis: COMPLETED")
else:
    log("Usage quantity information unavailable.")

log(
    "Cost per user: NOT CALCULATED "
    "(user-count data unavailable)."
)


# =====================================================
# FINAL SUMMARY
# =====================================================

log("\n==========================================")
log("WEEK 3 DAY 2 AND DAY 3 FINAL SUMMARY")
log("==========================================")

log(f"Azure Records: {len(df)}")
log(f"BilledCost: {billed_total:.6f}")
log(f"EffectiveCost: {effective_total:.6f}")

log(f"Analytics Rows: {len(analytics_df)}")
log(f"Allocation Rows: {len(allocation_df)}")
log(f"Commitment Summary Rows: {len(commitment_summary)}")

log("\nDay 2 Azure Cost Analytics: COMPLETED")
log("Day 3 Azure Cost Allocation: COMPLETED")
log("Day 3 Commitment Analysis: COMPLETED")

log("FOCUS 1.0 Compliance: NOT FULLY VERIFIED")

log("\nGenerated Files:")
log(str(ANALYTICS_FILE))
log(str(ALLOCATION_FILE))
log(str(COMMITMENT_FILE))
log(str(REPORT_FILE))

log("\nWEEK 3 DAY 2 AND DAY 3 PIPELINE COMPLETED")


# =====================================================
# SAVE FINAL REPORT
# =====================================================

report_text = "\n".join(report_lines) + "\n"

with open(
    REPORT_FILE,
    mode="w",
    encoding="utf-8"
) as report_file:
    report_file.write(report_text)

print("\nReport Saved Successfully:", REPORT_FILE)