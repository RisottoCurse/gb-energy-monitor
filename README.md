# GB Energy Monitor

An end-to-end data engineering project that monitors and visualises Great Britain's electricity generation mix using publicly available energy data.

## Overview

The project retrieves half-hourly electricity generation data from the NESO Carbon Intensity API, processes and validates it using PySpark, and stores it in Delta Lake within Databricks.

Interactive Databricks dashboards and a Streamlit application provide insights into electricity generation across different energy sources and time periods.

## Features

- REST API data ingestion and historical backfilling.
- Data transformation and validation using PySpark.
- Incremental data loading using Delta Lake MERGE operations.
- Automated pipeline execution using Lakeflow Jobs.
- Interactive visualisations with daily and monthly generation trends.
- Data completeness and duplicate detection.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | API ingestion and automation |
| PySpark | Data processing and validation |
| Databricks | Data engineering platform |
| Delta Lake | Data storage |
| SQL | Data modelling and analytics |
| Streamlit | Interactive web application |
| GitHub | Version control |

## Data Source

[NESO Carbon Intensity API](https://carbonintensity.org.uk/)

## Project Objectives

Demonstrate practical data engineering skills through the development of a reliable, automated data pipeline and accessible reporting tools within the renewable energy sector.