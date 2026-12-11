import os
from datetime import date, timedelta
from urllib.parse import urlsplit

import pandas as pd
import streamlit as st
from databricks import sql
from databricks.sdk.core import Config

st.set_page_config(page_title="GB Energy Monitor", layout="wide")
st.title("GB Energy Monitor")
st.caption("Great Britain electricity generation mix · Source: NESO")

selected = st.date_input(
    "Date range (UTC)",
    value=(date(2026, 9, 1), date(2026, 11, 25)),
)

if len(selected) != 2:
    st.info("Select a start date and an end date.")
    st.stop()

first_day, last_day = selected


@st.cache_data(ttl=300)
def load_daily_data(first_day, last_day):
    config = Config()
    warehouse_id = os.environ["DATABRICKS_WAREHOUSE_ID"]
    table_name = os.environ["GENERATION_TABLE"]

    query = f"""
        SELECT
            CAST(interval_start_utc AS DATE) AS utc_day,
            fuel,
            COUNT(DISTINCT CASE
                WHEN share IS NOT NULL THEN interval_start_utc
            END) AS half_hours,
            AVG(share) AS average_share_pct
        FROM {table_name}
        WHERE interval_start_utc >= CAST(? AS TIMESTAMP)
        AND interval_start_utc <  CAST(? AS TIMESTAMP)
        GROUP BY CAST(interval_start_utc AS DATE), fuel
        ORDER BY utc_day, fuel
    """

    with sql.connect(
        server_hostname=urlsplit(config.host).hostname,
        http_path=f"/sql/1.0/warehouses/{warehouse_id}",
        credentials_provider=lambda: config.authenticate,
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SET TIME ZONE 'UTC'")
            cursor.execute(query, [first_day, last_day + timedelta(days=1)])
            return pd.DataFrame.from_records(
                cursor.fetchall(),
                columns=["utc_day", "fuel", "half_hours", "average_share_pct"],
            )

daily = load_daily_data(first_day, last_day)

if daily.empty:
    st.info("No generation data was found for these dates.")
    st.stop()

daily["utc_day"] = pd.to_datetime(daily["utc_day"])
daily["complete_share_pct"] = daily["average_share_pct"].where(
    daily["half_hours"].eq(48)
)

calendar = pd.date_range(first_day, last_day, freq="D", name="utc_day")

shares = daily.pivot(
    index="utc_day",
    columns="fuel",
    values="complete_share_pct",
).reindex(calendar)

trend = st.radio("Trend", ["Daily average", "Seven-day rolling average"])

if trend == "Seven-day rolling average":
    trend_data = shares.rolling(window=7, min_periods=7).mean()
else:
    trend_data = shares

st.subheader("Generation share over time")
st.line_chart(trend_data, x_label="Date (UTC)", y_label="Share (%)")

month = shares.index.to_period("M").astype(str).rename("month")
monthly = shares.groupby(month).mean()
monthly_coverage = shares.groupby(month).count()

monthly_chart = monthly.reset_index().melt(
    id_vars="month",
    var_name="fuel",
    value_name="average_share_pct",
)

st.subheader("Average share by month")
st.bar_chart(
    monthly_chart,
    x="month",
    y="average_share_pct",
    color="fuel",
    stack=False,
    y_label="Share (%)",
)

st.subheader("Complete days by category and month")
st.dataframe(monthly_coverage)