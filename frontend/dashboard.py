
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "finops.duckdb"

st.set_page_config(
    page_title="FinOpsFlow Dashboard",
    page_icon="☁️",
    layout="wide"
)

st.title("☁️ FinOpsFlow")
st.subheader("Cloud Cost Intelligence & Unit Economics Engine")
st.caption("AWS and Azure cloud cost analytics")

if not DB_PATH.exists():
    st.error(f"DuckDB database not found: {DB_PATH}")
    st.stop()

try:
    con = duckdb.connect(str(DB_PATH), read_only=True)

    # Cloud provider summary
    provider_data = con.execute("""
        SELECT
            cloud_provider,
            COUNT(*) AS total_records,
            ROUND(SUM(BilledCost), 2) AS billed_cost,
            ROUND(SUM(EffectiveCost), 2) AS effective_cost
        FROM unified_cloud_costs
        GROUP BY cloud_provider
        ORDER BY billed_cost DESC
    """).fetchdf()

    # Monthly spending
    monthly_data = con.execute("""
        SELECT
            cloud_provider,
            DATE_TRUNC('month', usage_date)::DATE AS usage_month,
            ROUND(SUM(BilledCost), 2) AS monthly_cost
        FROM unified_cloud_costs
        GROUP BY cloud_provider, DATE_TRUNC('month', usage_date)
        ORDER BY usage_month
    """).fetchdf()

    # Top services
    service_data = con.execute("""
        SELECT
            cloud_provider,
            service_name,
            ROUND(SUM(BilledCost), 2) AS total_cost
        FROM unified_cloud_costs
        GROUP BY cloud_provider, service_name
        ORDER BY total_cost DESC
        LIMIT 10
    """).fetchdf()

    # Daily spending
    daily_data = con.execute("""
        SELECT
            cloud_provider,
            CAST(usage_date AS DATE) AS usage_day,
            ROUND(SUM(BilledCost), 2) AS daily_cost
        FROM unified_cloud_costs
        GROUP BY cloud_provider, CAST(usage_date AS DATE)
        ORDER BY usage_day
    """).fetchdf()

    # Existing SQL anomaly detection
    anomaly_data = con.execute("""
        WITH daily_costs AS (
            SELECT
                cloud_provider,
                CAST(usage_date AS DATE) AS usage_day,
                SUM(BilledCost) AS daily_cost
            FROM unified_cloud_costs
            GROUP BY cloud_provider, CAST(usage_date AS DATE)
        ),
        statistics AS (
            SELECT
                cloud_provider,
                AVG(daily_cost) AS average_cost,
                STDDEV_SAMP(daily_cost) AS std_deviation
            FROM daily_costs
            GROUP BY cloud_provider
        )
        SELECT
            d.cloud_provider,
            d.usage_day,
            ROUND(d.daily_cost, 2) AS daily_cost,
            ROUND(s.average_cost, 2) AS average_cost,
            ROUND(s.average_cost + 3 * s.std_deviation, 2) AS upper_limit,
            'ANOMALY' AS status
        FROM daily_costs d
        JOIN statistics s
            ON d.cloud_provider = s.cloud_provider
        WHERE d.daily_cost > s.average_cost + 3 * s.std_deviation
        ORDER BY d.daily_cost DESC
    """).fetchdf()

    # Isolation Forest results
    ml_anomaly_data = con.execute("""
        SELECT
            ProviderName AS cloud_provider,
            usage_date,
            total_billed_cost,
            total_effective_cost,
            record_count,
            anomaly_status
        FROM isolation_forest_anomalies
        ORDER BY usage_date
    """).fetchdf()

    con.close()

    # Summary calculations
    total_records = int(provider_data["total_records"].sum())
    total_billed = provider_data["billed_cost"].sum()
    total_effective = provider_data["effective_cost"].sum()

    ml_anomalies = ml_anomaly_data[
        ml_anomaly_data["anomaly_status"] == "Anomaly"
    ]

    st.divider()

    # Cloud spending overview
    st.header("Cloud Spending Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", f"{total_records:,}")
    col2.metric("Total Billed Cost", f"${total_billed:,.2f}")
    col3.metric("Total Effective Cost", f"${total_effective:,.2f}")

    st.divider()

    # Provider comparison
    st.header("Cloud Provider Comparison")

    st.dataframe(
        provider_data,
        width="stretch",
        hide_index=True
    )

    fig_provider = px.bar(
        provider_data,
        x="cloud_provider",
        y="billed_cost",
        color="cloud_provider",
        title="AWS vs Azure Billed Cost",
        labels={
            "cloud_provider": "Cloud Provider",
            "billed_cost": "Billed Cost ($)"
        },
        text_auto=".2s"
    )

    st.plotly_chart(fig_provider, use_container_width=True)

    st.divider()

    # Monthly trends
    st.header("Monthly Cloud Spending Trends")

    fig_monthly = px.line(
        monthly_data,
        x="usage_month",
        y="monthly_cost",
        color="cloud_provider",
        markers=True,
        title="Monthly Billed Cost",
        labels={
            "usage_month": "Month",
            "monthly_cost": "Billed Cost ($)"
        }
    )

    st.plotly_chart(fig_monthly, use_container_width=True)

    st.caption(
        "Note: AWS and Azure datasets cover different date ranges. "
        "Compare their monthly trends within their respective periods."
    )

    st.divider()

    # Service costs
    st.header("Top 10 Services by Cloud Cost")

    fig_services = px.bar(
        service_data.sort_values("total_cost"),
        x="total_cost",
        y="service_name",
        color="cloud_provider",
        orientation="h",
        title="Top 10 Services",
        labels={
            "total_cost": "Billed Cost ($)",
            "service_name": "Service"
        }
    )

    st.plotly_chart(fig_services, use_container_width=True)

    st.dataframe(
        service_data,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # Daily spending
    st.header("Daily Cloud Spending")

    fig_daily = px.line(
        daily_data,
        x="usage_day",
        y="daily_cost",
        color="cloud_provider",
        title="Daily Billed Cost",
        markers=True,
        labels={
            "usage_day": "Date",
            "daily_cost": "Daily Cost ($)"
        }
    )

    st.plotly_chart(fig_daily, use_container_width=True)

    st.divider()

    # SQL anomaly detection
    st.header("Unusual Cloud Spending Detection")

    if anomaly_data.empty:
        st.success("No unusual spending detected.")
    else:
        st.warning(
            f"{len(anomaly_data)} unusual spending record(s) detected."
        )

        st.dataframe(
            anomaly_data,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # Machine learning anomaly detection
    st.header("Machine Learning Anomaly Detection")

    st.caption(
        "Isolation Forest identifies unusual cloud spending patterns "
        "using daily billed cost, effective cost and record count."
    )

    ml_col1, ml_col2, ml_col3 = st.columns(3)

    ml_col1.metric(
        "Records Analyzed",
        f"{len(ml_anomaly_data)}"
    )

    ml_col2.metric(
        "ML Anomalies",
        f"{len(ml_anomalies)}"
    )

    ml_col3.metric(
        "Normal Records",
        f"{len(ml_anomaly_data) - len(ml_anomalies)}"
    )

    if ml_anomalies.empty:
        st.success("No ML anomalies detected.")
    else:
        st.warning(
            f"{len(ml_anomalies)} unusual spending pattern(s) "
            "identified by Isolation Forest."
        )

        st.subheader("AWS and Azure ML Anomaly Comparison")

        provider_anomalies = (
            ml_anomalies.groupby("cloud_provider")
            .size()
            .reset_index(name="anomaly_count")
        )

        fig_ml_provider = px.bar(
            provider_anomalies,
            x="cloud_provider",
            y="anomaly_count",
            color="cloud_provider",
            title="Anomalies Detected by Provider",
            labels={
                "cloud_provider": "Cloud Provider",
                "anomaly_count": "Number of Anomalies"
            },
            text_auto=True
        )

        st.plotly_chart(
            fig_ml_provider,
            use_container_width=True
        )

        st.subheader("Detected Anomaly Details")

        st.dataframe(
            ml_anomalies,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Daily Spending with ML Anomalies")

        fig_ml_daily = px.scatter(
            ml_anomaly_data,
            x="usage_date",
            y="total_billed_cost",
            color="anomaly_status",
            symbol="anomaly_status",
            facet_row="cloud_provider",
            hover_data=[
                "total_effective_cost",
                "record_count"
            ],
            title="Isolation Forest Daily Spending Analysis",
            labels={
                "usage_date": "Date",
                "total_billed_cost": "Billed Cost ($)",
                "anomaly_status": "Detection Status"
            }
        )

        st.plotly_chart(
            fig_ml_daily,
            use_container_width=True
        )

    st.caption(
        "Note: Isolation Forest flags unusual observations, "
        "not necessarily billing errors. Results should be "
        "validated before taking action."
    )

    st.divider()

    st.caption(
        "FinOpsFlow | DuckDB-powered Cloud Cost Analytics "
        "| Machine Learning Anomaly Detection"
    )

except Exception as error:
    st.error(f"Dashboard error: {error}")
    st.info(
        "Check that the unified_cloud_costs view and "
        "isolation_forest_anomalies table exist."
    )
