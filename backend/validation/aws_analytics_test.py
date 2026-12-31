
from pathlib import Path
import math
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = (
    PROJECT_ROOT / "data" / "processed" / "aws" / "aws_cur_focus.parquet"
)

ANALYTICS_DIR = PROJECT_ROOT / "reports" / "aws_analytics"
VISUALIZATION_DIR = ANALYTICS_DIR / "visualizations"
INSIGHTS_FILE = PROJECT_ROOT / "reports" / "aws_cost_insights_day4.md"

REPORT_FILE = PROJECT_ROOT / "reports" / "aws_analytics_test_day5.md"

TOLERANCE = 0.000001


def main():
    results = []

    def record(name, passed, details):
        status = "PASSED" if passed else "FAILED"
        results.append((name, status, details))
        print(f"{status}: {name} - {details}")

    # 1. Check source dataset
    if DATA_FILE.exists():
        df = pd.read_parquet(DATA_FILE)
        record(
            "Source Parquet file",
            len(df) > 0,
            f"{len(df)} records loaded",
        )
    else:
        df = None
        record("Source Parquet file", False, "File not found")

    # 2. Check CSV outputs
    csv_files = {
        "Service analysis": (
            "aws_service_cost_analysis.csv",
            16,
        ),
        "Region analysis": (
            "aws_region_cost_analysis.csv",
            18,
        ),
        "Daily analysis": (
            "aws_daily_cost_analysis.csv",
            31,
        ),
    }

    outputs = {}

    for name, (filename, expected_rows) in csv_files.items():
        path = ANALYTICS_DIR / filename

        if path.exists():
            try:
                result = pd.read_csv(path)
                outputs[name] = result

                passed = (
                    len(result) == expected_rows
                    and {"RecordCount", "BilledCost", "EffectiveCost"}
                    .issubset(result.columns)
                )

                record(
                    name,
                    passed,
                    f"{len(result)} rows; expected {expected_rows}",
                )
            except Exception as error:
                record(name, False, str(error))
        else:
            record(name, False, "CSV file not found")

    # 3. Verify record counts and cost reconciliation
    if df is not None:
        for name, result in outputs.items():
            if name == "Service analysis":
                expected_count = len(df)
            elif name == "Region analysis":
                expected_count = len(df)
            else:
                expected_count = len(df)

            actual_count = int(result["RecordCount"].sum())

            record(
                f"{name} record count",
                actual_count == expected_count,
                f"Expected {expected_count}; actual {actual_count}",
            )

        if len(outputs) == 3:
            source_total = df["BilledCost"].sum()

            for name, result in outputs.items():
                actual_total = result["BilledCost"].sum()

                passed = math.isclose(
                    source_total,
                    actual_total,
                    rel_tol=0,
                    abs_tol=TOLERANCE,
                )

                record(
                    f"{name} BilledCost reconciliation",
                    passed,
                    f"Source {source_total:.6f}; analysis {actual_total:.6f}",
                )

    # 4. Verify PNG visualizations
    png_files = [
        "aws_top_services.png",
        "aws_region_costs.png",
        "aws_daily_cost_trend.png",
    ]

    for filename in png_files:
        path = VISUALIZATION_DIR / filename

        valid = (
            path.exists()
            and path.stat().st_size > 1000
            and path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
        )

        record(
            f"Visualization: {filename}",
            valid,
            "Valid PNG file" if valid else "Missing or invalid PNG",
        )

    # 5. Verify insights report
    report_valid = (
        INSIGHTS_FILE.exists()
        and INSIGHTS_FILE.stat().st_size > 0
    )

    record(
        "Day 4 insights report",
        report_valid,
        "Report exists" if report_valid else "Report missing or empty",
    )

    # 6. Generate final test report
    passed_count = sum(status == "PASSED" for _, status, _ in results)
    failed_count = sum(status == "FAILED" for _, status, _ in results)

    overall = "PASSED" if failed_count == 0 else "PARTIAL / FAILED"

    lines = [
        "# Week 3 Day 5 - AWS Analytics Test Report",
        "",
        "## Test Summary",
        "",
        f"- Total checks: {len(results)}",
        f"- Passed: {passed_count}",
        f"- Failed: {failed_count}",
        f"- Overall result: {overall}",
        "",
        "## Test Results",
        "",
        "| Test | Status | Details |",
        "|---|---|---|",
    ]

    for name, status, details in results:
        safe_details = details.replace("|", "/")
        lines.append(f"| {name} | {status} | {safe_details} |")

    lines.extend([
        "",
        "## Conclusion",
        "",
        (
            "All AWS analytics tests passed."
            if failed_count == 0
            else "Some tests require investigation. Review the failed checks."
        ),
        "",
        "The tests cover the historical December 2018 AWS CUR sample dataset.",
    ])

    REPORT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n--------------------------------")
    print(f"Total checks: {len(results)}")
    print(f"Passed: {passed_count}")
    print(f"Failed: {failed_count}")
    print(f"Overall: {overall}")
    print(f"Test report: {REPORT_FILE}")
    print("--------------------------------")

    if failed_count:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
