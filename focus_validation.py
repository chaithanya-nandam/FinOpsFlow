import pandas as pd
import duckdb
from pathlib import Path
from datetime import datetime, timezone
import json
import math

# ============================================================
# FINOPSFLOW - WEEK 2 DAY 3
# AZURE FOCUS SCHEMA AND DATA QUALITY VALIDATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = PROJECT_DIR / "data" / "processed" / "azure"

INPUT_PARQUET = INPUT_DIR / "azure_focus_normalized.parquet"
INPUT_CSV = INPUT_DIR / "azure_focus_normalized.csv"

REPORT_FILE = INPUT_DIR / "azure_focus_validation_report.txt"
ISSUES_FILE = INPUT_DIR / "azure_focus_validation_issues.csv"
SCHEMA_FILE = INPUT_DIR / "azure_focus_schema_validation.csv"
DUPLICATES_FILE = INPUT_DIR / "azure_focus_duplicate_analysis.csv"
SUMMARY_FILE = INPUT_DIR / "azure_focus_validation_summary.json"

INPUT_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# CONFIGURATION
# ============================================================

EXPECTED_RECORDS = 135272

EXPECTED_BILLED_COST = 35445.859030004576
EXPECTED_EFFECTIVE_COST = 36040.596124704825

COST_TOLERANCE = 0.0001

# FOCUS 1.0 column inventory.
# Presence is checked separately from conditional nullability.
# This is not a complete rules-engine implementation.

FOCUS_COLUMNS = [
    "AvailabilityZone",
    "BilledCost",
    "BillingAccountId",
    "BillingAccountName",
    "BillingCurrency",
    "BillingPeriodEnd",
    "BillingPeriodStart",
    "ChargeCategory",
    "ChargeClass",
    "ChargeDescription",
    "ChargeFrequency",
    "ChargePeriodEnd",
    "ChargePeriodStart",
    "CommitmentDiscountCategory",
    "CommitmentDiscountId",
    "CommitmentDiscountName",
    "CommitmentDiscountStatus",
    "CommitmentDiscountType",
    "ConsumedQuantity",
    "ConsumedUnit",
    "ContractedCost",
    "ContractedUnitPrice",
    "EffectiveCost",
    "InvoiceIssuerName",
    "ListCost",
    "ListUnitPrice",
    "PricingCategory",
    "PricingQuantity",
    "PricingUnit",
    "ProviderName",
    "PublisherName",
    "RegionId",
    "RegionName",
    "ResourceId",
    "ResourceName",
    "ResourceType",
    "ServiceCategory",
    "ServiceName",
    "SkuId",
    "SkuPriceId",
    "SubAccountId",
    "SubAccountName",
    "Tags"
]

# These are core fields that must be present and non-null
# for the checks implemented by this pipeline.

CORE_COLUMNS = [
    "BilledCost",
    "EffectiveCost",
    "BillingAccountId",
    "BillingCurrency",
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "ChargeCategory",
    "ProviderName"
]

DATE_COLUMNS = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]

COST_COLUMNS = [
    "BilledCost",
    "EffectiveCost"
]

ALLOWED_CHARGE_CATEGORIES = {
    "Usage",
    "Purchase",
    "Credit",
    "Tax",
    "Adjustment"
}

ALLOWED_PRICING_CATEGORIES = {
    "Standard",
    "Committed",
    "Dynamic",
    "Other"
}

ALLOWED_CHARGE_FREQUENCIES = {
    "One-Time",
    "Recurring",
    "Usage-Based"
}

# ============================================================
# HELPER FUNCTIONS
# ============================================================

issues = []
report_lines = []


def log(message=""):
    text = str(message)
    print(text, flush=True)
    report_lines.append(text)


def add_issue(
    check_name,
    severity,
    affected_rows,
    description
):
    issues.append({
        "Check": check_name,
        "Severity": severity,
        "AffectedRows": int(affected_rows),
        "Description": description
    })


def check_result(name, passed):
    status = "PASSED" if passed else "FAILED"
    log(f"{name}: {status}")
    return passed


def safe_numeric(series):
    return pd.to_numeric(series, errors="coerce")


def is_blank(series):
    text = series.astype("string")
    return series.isna() | text.str.strip().eq("").fillna(False)


def valid_cost(value):
    return math.isfinite(float(value))


# ============================================================
# STEP 1: CHECK INPUT FILES
# ============================================================

log("\n=== DAY 3: AZURE FOCUS VALIDATION ===")

if not INPUT_PARQUET.exists():
    raise FileNotFoundError(
        f"Parquet file not found: {INPUT_PARQUET}"
    )

log("Input Parquet:")
log(INPUT_PARQUET)

# ============================================================
# STEP 2: READ PARQUET USING DUCKDB
# ============================================================

log("\n=== READING PARQUET ===")

con = duckdb.connect(database=":memory:")

try:
    df = con.execute(
        "SELECT * FROM read_parquet(?)",
        [str(INPUT_PARQUET)]
    ).fetchdf()

    parquet_schema = con.execute(
        "DESCRIBE SELECT * FROM read_parquet(?)",
        [str(INPUT_PARQUET)]
    ).fetchdf()

    log(f"Total Records: {len(df)}")
    log(f"Total Columns: {len(df.columns)}")

    # ========================================================
    # STEP 3: RECORD COUNT VALIDATION
    # ========================================================

    log("\n=== RECORD COUNT VALIDATION ===")

    record_count_pass = len(df) == EXPECTED_RECORDS

    log(f"Expected Records: {EXPECTED_RECORDS}")
    log(f"Actual Records: {len(df)}")

    check_result(
        "Record Count",
        record_count_pass
    )

    if not record_count_pass:
        add_issue(
            "Record Count",
            "ERROR",
            abs(len(df) - EXPECTED_RECORDS),
            "Normalized record count differs from Day 2."
        )

    # ========================================================
    # STEP 4: FOCUS SCHEMA COVERAGE
    # ========================================================

    log("\n=== FOCUS SCHEMA VALIDATION ===")

    schema_rows = []

    for column in FOCUS_COLUMNS:

        present = column in df.columns

        schema_rows.append({
            "FOCUSColumn": column,
            "Present": present,
            "Status": "PRESENT" if present else "MISSING"
        })

    schema_df = pd.DataFrame(schema_rows)

    schema_df.to_csv(
        SCHEMA_FILE,
        index=False
    )

    missing_focus_columns = schema_df.loc[
        ~schema_df["Present"],
        "FOCUSColumn"
    ].tolist()

    log(f"FOCUS Columns Checked: {len(FOCUS_COLUMNS)}")
    log(f"Present: {len(FOCUS_COLUMNS) - len(missing_focus_columns)}")
    log(f"Missing: {len(missing_focus_columns)}")

    if missing_focus_columns:
        log("\nMissing FOCUS Columns:")

        for column in missing_focus_columns:
            log(f" - {column}")

        add_issue(
            "FOCUS Schema Coverage",
            "REVIEW",
            len(missing_focus_columns),
            "Missing columns: "
            + ", ".join(missing_focus_columns)
        )

    # ========================================================
    # STEP 5: CORE COLUMN VALIDATION
    # ========================================================

    log("\n=== CORE COLUMN VALIDATION ===")

    missing_core_columns = [
        column for column in CORE_COLUMNS
        if column not in df.columns
    ]

    if missing_core_columns:
        add_issue(
            "Core Columns",
            "ERROR",
            len(missing_core_columns),
            "Missing: " + ", ".join(missing_core_columns)
        )

        raise ValueError(
            f"Missing core columns: {missing_core_columns}"
        )

    core_missing = 0

    for column in CORE_COLUMNS:

        missing = int(is_blank(df[column]).sum())

        log(f"{column}: {missing} missing")

        core_missing += missing

        if missing:
            add_issue(
                f"Missing {column}",
                "ERROR",
                missing,
                "Core field contains missing values."
            )

    core_pass = core_missing == 0

    check_result(
        "Core Column Validation",
        core_pass
    )

    # ========================================================
    # STEP 6: NULL VALUE ANALYSIS
    # ========================================================

    log("\n=== NULL VALUE ANALYSIS ===")

    null_counts = df.isna().sum()

    for column, count in null_counts.items():

        if count > 0:
            log(f"{column}: {count}")

    # Nullable fields are reported without being filled.

    if "SubAccountId" in df.columns:

        missing_subaccount = int(
            is_blank(df["SubAccountId"]).sum()
        )

        log(
            f"Missing SubAccountId: {missing_subaccount}"
        )

    if "ResourceName" in df.columns:

        missing_resource = int(
            is_blank(df["ResourceName"]).sum()
        )

        log(
            f"Missing ResourceName: {missing_resource}"
        )

    # ========================================================
    # STEP 7: COST VALIDATION
    # ========================================================

    log("\n=== COST VALIDATION ===")

    billed = safe_numeric(df["BilledCost"])
    effective = safe_numeric(df["EffectiveCost"])

    invalid_billed = int(
        (billed.isna() | ~pd.Series(
            [valid_cost(x) if pd.notna(x) else False for x in billed],
            index=df.index
        )).sum()
    )

    invalid_effective = int(
        (effective.isna() | ~pd.Series(
            [valid_cost(x) if pd.notna(x) else False for x in effective],
            index=df.index
        )).sum()
    )

    billed_total = float(billed.sum())
    effective_total = float(effective.sum())

    billed_difference = abs(
        billed_total - EXPECTED_BILLED_COST
    )

    effective_difference = abs(
        effective_total - EXPECTED_EFFECTIVE_COST
    )

    billed_pass = (
        invalid_billed == 0
        and billed_difference <= COST_TOLERANCE
    )

    effective_pass = (
        invalid_effective == 0
        and effective_difference <= COST_TOLERANCE
    )

    log(f"BilledCost Total: {billed_total}")
    log(f"EffectiveCost Total: {effective_total}")

    log(f"BilledCost Difference: {billed_difference}")
    log(f"EffectiveCost Difference: {effective_difference}")

    check_result("BilledCost", billed_pass)
    check_result("EffectiveCost", effective_pass)

    if not billed_pass:
        add_issue(
            "BilledCost",
            "ERROR",
            max(1, invalid_billed),
            "Invalid cost values or reconciliation mismatch."
        )

    if not effective_pass:
        add_issue(
            "EffectiveCost",
            "ERROR",
            max(1, invalid_effective),
            "Invalid cost values or reconciliation mismatch."
        )

    # ========================================================
    # STEP 8: DATE VALIDATION
    # ========================================================

    log("\n=== DATE VALIDATION ===")

    parsed_dates = {}

    for column in DATE_COLUMNS:

        if column not in df.columns:
            add_issue(
                "Date Column",
                "ERROR",
                1,
                f"Missing date column: {column}"
            )
            continue

        parsed_dates[column] = pd.to_datetime(
            df[column],
            errors="coerce",
            utc=True
        )

        invalid_dates = int(
            parsed_dates[column].isna().sum()
        )

        log(f"{column} invalid: {invalid_dates}")

        if invalid_dates:
            add_issue(
                f"Invalid {column}",
                "ERROR",
                invalid_dates,
                "Missing or unparseable date."
            )

    billing_period_invalid = int((
        parsed_dates["BillingPeriodEnd"]
        <= parsed_dates["BillingPeriodStart"]
    ).sum())

    charge_period_invalid = int((
        parsed_dates["ChargePeriodEnd"]
        <= parsed_dates["ChargePeriodStart"]
    ).sum())

    log(
        f"Invalid Billing Periods: {billing_period_invalid}"
    )

    log(
        f"Invalid Charge Periods: {charge_period_invalid}"
    )

    if billing_period_invalid:
        add_issue(
            "Billing Period",
            "ERROR",
            billing_period_invalid,
            "BillingPeriodEnd must be after BillingPeriodStart."
        )

    if charge_period_invalid:
        add_issue(
            "Charge Period",
            "ERROR",
            charge_period_invalid,
            "ChargePeriodEnd must be after ChargePeriodStart."
        )

    # ========================================================
    # STEP 9: CHARGE CATEGORY VALIDATION
    # ========================================================

    log("\n=== CHARGE CATEGORY VALIDATION ===")

    charge_values = df["ChargeCategory"].astype("string")

    invalid_charge = (
        charge_values.notna()
        & ~charge_values.isin(ALLOWED_CHARGE_CATEGORIES)
    )

    invalid_charge_count = int(invalid_charge.sum())

    log(f"Invalid Charge Categories: {invalid_charge_count}")

    if invalid_charge_count:
        add_issue(
            "Charge Category",
            "ERROR",
            invalid_charge_count,
            "Unexpected ChargeCategory values."
        )

    log("\nCharge Category Breakdown:")

    log(
        df["ChargeCategory"]
        .value_counts(dropna=False)
        .to_string()
    )

    # ========================================================
    # STEP 10: PRICING CATEGORY VALIDATION
    # ========================================================

    log("\n=== PRICING CATEGORY VALIDATION ===")

    if "PricingCategory" in df.columns:

        pricing_values = df["PricingCategory"].astype("string")

        invalid_pricing = (
            pricing_values.notna()
            & ~pricing_values.isin(
                ALLOWED_PRICING_CATEGORIES
            )
        )

        invalid_pricing_count = int(
            invalid_pricing.sum()
        )

        log(
            f"Invalid Pricing Categories: {invalid_pricing_count}"
        )

        if invalid_pricing_count:
            add_issue(
                "Pricing Category",
                "ERROR",
                invalid_pricing_count,
                "Unexpected PricingCategory values."
            )

        log("\nPricing Category Breakdown:")

        log(
            df["PricingCategory"]
            .value_counts(dropna=False)
            .to_string()
        )

    # ========================================================
    # STEP 11: CHARGE FREQUENCY VALIDATION
    # ========================================================

    log("\n=== CHARGE FREQUENCY VALIDATION ===")

    if "ChargeFrequency" in df.columns:

        frequency_values = (
            df["ChargeFrequency"].astype("string")
        )

        invalid_frequency = (
            frequency_values.notna()
            & ~frequency_values.isin(
                ALLOWED_CHARGE_FREQUENCIES
            )
        )

        invalid_frequency_count = int(
            invalid_frequency.sum()
        )

        log(
            f"Invalid Charge Frequencies: {invalid_frequency_count}"
        )

        if invalid_frequency_count:
            add_issue(
                "Charge Frequency",
                "REVIEW",
                invalid_frequency_count,
                "Unexpected frequency values, possibly Other."
            )

    # ========================================================
    # STEP 12: CURRENCY VALIDATION
    # ========================================================

    log("\n=== CURRENCY VALIDATION ===")

    currency_values = (
        df["BillingCurrency"]
        .astype("string")
        .str.strip()
    )

    invalid_currency = (
        currency_values.isna()
        | ~currency_values.str.fullmatch(
            r"[A-Z]{3}",
            na=False
        )
    )

    invalid_currency_count = int(
        invalid_currency.sum()
    )

    log(f"Invalid Currency Codes: {invalid_currency_count}")

    if invalid_currency_count:
        add_issue(
            "Billing Currency",
            "ERROR",
            invalid_currency_count,
            "Currency must use a three-letter uppercase code."
        )

    # ========================================================
    # STEP 13: DUPLICATE ANALYSIS
    # ========================================================

    log("\n=== DUPLICATE ANALYSIS ===")

    duplicate_mask = df.duplicated(
        keep="first"
    )

    duplicate_count = int(
        duplicate_mask.sum()
    )

    log(f"Duplicate Projected Rows: {duplicate_count}")

    # Retain every record.
    # This output is only a summary, not deduplication.

    duplicate_groups = (
        df.fillna("<NULL>")
        .astype(str)
        .value_counts(dropna=False)
        .reset_index(name="RecordCount")
    )

    duplicate_groups = duplicate_groups[
        duplicate_groups["RecordCount"] > 1
    ].sort_values(
        "RecordCount",
        ascending=False
    )

    duplicate_groups.head(100).to_csv(
        DUPLICATES_FILE,
        index=False
    )

    log(
        f"Duplicate Groups: {len(duplicate_groups)}"
    )

    log(
        "Duplicates preserved. No billing records deleted."
    )

    if duplicate_count:
        add_issue(
            "Duplicate Projected Rows",
            "REVIEW",
            duplicate_count,
            "Identical normalized rows require source-level investigation."
        )

    # ========================================================
    # STEP 14: PARQUET TYPE VALIDATION
    # ========================================================

    log("\n=== PARQUET DATA TYPE VALIDATION ===")

    log(parquet_schema.to_string(index=False))

    schema_types = dict(
        zip(
            parquet_schema["column_name"],
            parquet_schema["column_type"]
        )
    )

    numeric_type_words = (
        "DOUBLE",
        "FLOAT",
        "DECIMAL",
        "INTEGER",
        "BIGINT",
        "SMALLINT",
        "HUGEINT",
        "REAL"
    )

    for column in COST_COLUMNS:

        data_type = schema_types.get(
            column,
            "MISSING"
        ).upper()

        numeric_pass = any(
            word in data_type
            for word in numeric_type_words
        )

        check_result(
            f"{column} Numeric Type",
            numeric_pass
        )

        if not numeric_pass:
            add_issue(
                "Parquet Data Type",
                "ERROR",
                1,
                f"{column} has type {data_type}"
            )

    for column in DATE_COLUMNS:

        data_type = schema_types.get(
            column,
            "MISSING"
        ).upper()

        date_type_pass = (
            "DATE" in data_type
            or "TIMESTAMP" in data_type
        )

        check_result(
            f"{column} Date Type",
            date_type_pass
        )

        if not date_type_pass:
            add_issue(
                "Parquet Date Type",
                "ERROR",
                1,
                f"{column} has type {data_type}"
            )

    # ========================================================
    # STEP 15: DUCKDB INTEGRATION TEST
    # ========================================================

    log("\n=== DUCKDB INTEGRATION TEST ===")

    duckdb_result = con.execute(
        """
        SELECT
            COUNT(*) AS TotalRecords,
            SUM(BilledCost) AS TotalBilledCost,
            SUM(EffectiveCost) AS TotalEffectiveCost
        FROM read_parquet(?)
        """,
        [str(INPUT_PARQUET)]
    ).fetchone()

    duckdb_records = int(duckdb_result[0])
    duckdb_billed = float(duckdb_result[1])
    duckdb_effective = float(duckdb_result[2])

    duckdb_pass = (
        duckdb_records == EXPECTED_RECORDS
        and abs(
            duckdb_billed - EXPECTED_BILLED_COST
        ) <= COST_TOLERANCE
        and abs(
            duckdb_effective - EXPECTED_EFFECTIVE_COST
        ) <= COST_TOLERANCE
    )

    log(f"DuckDB Records: {duckdb_records}")
    log(f"DuckDB BilledCost: {duckdb_billed}")
    log(f"DuckDB EffectiveCost: {duckdb_effective}")

    check_result(
        "DuckDB Integration",
        duckdb_pass
    )

    if not duckdb_pass:
        add_issue(
            "DuckDB Integration",
            "ERROR",
            1,
            "DuckDB totals do not match Day 2."
        )

    # ========================================================
    # STEP 16: OPTIONAL CSV COMPARISON
    # ========================================================

    log("\n=== CSV COMPARISON ===")

    if INPUT_CSV.exists():

        csv_rows = sum(
            1 for _ in open(
                INPUT_CSV,
                encoding="utf-8"
            )
        ) - 1

        csv_count_pass = (
            csv_rows == len(df)
        )

        log(f"CSV Records: {csv_rows}")

        check_result(
            "CSV vs Parquet Record Count",
            csv_count_pass
        )

        if not csv_count_pass:
            add_issue(
                "CSV Record Count",
                "ERROR",
                abs(csv_rows - len(df)),
                "CSV and Parquet row counts differ."
            )

    else:
        log("CSV not available. Comparison skipped.")

    # ========================================================
    # STEP 17: EXPORT ISSUES
    # ========================================================

    log("\n=== GENERATING VALIDATION OUTPUTS ===")

    issues_df = pd.DataFrame(
        issues,
        columns=[
            "Check",
            "Severity",
            "AffectedRows",
            "Description"
        ]
    )

    issues_df.to_csv(
        ISSUES_FILE,
        index=False
    )

    error_count = int(
        (issues_df["Severity"] == "ERROR").sum()
    )

    review_count = int(
        (issues_df["Severity"] == "REVIEW").sum()
    )

    # A clean technical validation is different from
    # full FOCUS specification compliance.

    technical_pass = (
        record_count_pass
        and core_pass
        and billed_pass
        and effective_pass
        and duckdb_pass
        and error_count == 0
    )

    summary = {
        "Project": "FinOpsFlow",
        "Week": 2,
        "Day": 3,
        "ValidationTimeUTC": datetime.now(
            timezone.utc
        ).isoformat(),
        "InputFile": str(INPUT_PARQUET),
        "Records": len(df),
        "Columns": len(df.columns),
        "ExpectedRecords": EXPECTED_RECORDS,
        "BilledCost": billed_total,
        "EffectiveCost": effective_total,
        "BilledCostDifference": billed_difference,
        "EffectiveCostDifference": effective_difference,
        "DuplicateProjectedRows": duplicate_count,
        "MissingFOCUSColumns": missing_focus_columns,
        "ErrorChecks": error_count,
        "ReviewChecks": review_count,
        "TechnicalValidationPassed": technical_pass,
        "FullFOCUSComplianceVerified": False
    }

    SUMMARY_FILE.write_text(
        json.dumps(
            summary,
            indent=4,
            default=str
        ),
        encoding="utf-8"
    )

    # ========================================================
    # STEP 18: FINAL REPORT
    # ========================================================

    log("\n=== FINAL DAY 3 RESULTS ===")

    log(f"Total Records: {len(df)}")
    log(f"Total Columns: {len(df.columns)}")
    log(f"Duplicate Projected Rows: {duplicate_count}")

    log(f"Error Checks: {error_count}")
    log(f"Review Checks: {review_count}")

    check_result(
        "Technical Validation",
        technical_pass
    )

    log(
        "Full FOCUS 1.0 Compliance: NOT YET VERIFIED"
    )

    log("\nGenerated Files:")
    log(REPORT_FILE)
    log(ISSUES_FILE)
    log(SCHEMA_FILE)
    log(DUPLICATES_FILE)
    log(SUMMARY_FILE)

    REPORT_FILE.write_text(
        "\n".join(report_lines),
        encoding="utf-8"
    )

    log("\nDAY 3 VALIDATION COMPLETED")

finally:
    con.close()