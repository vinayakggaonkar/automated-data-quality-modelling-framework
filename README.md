\# Automated Data Quality \& Modelling Database Framework



\## Overview

This project simulates an enterprise-grade Retail Personal Loan data pipeline designed to automate data quality validation and modelling dataset creation for credit risk (PD) modelling workflows.



The framework replicates real-world risk data engineering practices including schema validation, null threshold detection, domain rule validation, anomaly detection, configurable auto-fix logic, and SQL-based audit logging.



\## Business Context

Retail credit risk modelling teams often face delays due to inconsistent upstream data feeds, schema drift, and manual data cleaning. This project demonstrates a structured solution to automate validation, logging, correction, and modelling dataset preparation.



\## Dataset



The retail loan portfolio dataset used in this project is derived from the publicly available Lending Club loan data (2007–2020Q3).



Original Dataset Source:

https://www.kaggle.com/datasets/wordsforthewise/lending-club



File used:

Loan\_status\_2007-2020Q3.csv (renamed locally)



Note:

The raw dataset is not included in this repository due to size constraints. Users can download it from the link above and place it inside the Dataset/ folder.



\## Architecture



Raw Data → Validation Layer → Processed Layer → Modelling Layer



\- Raw portfolio extraction

\- Automated data quality checks

\- Batch-level logging with timestamps

\- Configurable fail vs auto-fix logic

\- SQL persistence for audit traceability

\- Modelling-ready dataset export



\## Key Features



\- Null threshold validation

\- Domain rule validation (financial constraints)

\- Loan-to-income anomaly detection

\- Severity classification (High / Medium)

\- Configurable DQ handling mode

\- Median imputation strategy

\- Financial sign correction

\- Ratio-based outlier capping

\- SQLite-based governance logging

\- Modelling dataset export for ML workflows



\## Tech Stack



\- Python (Pandas, NumPy)

\- SQL (SQLite)

\- Git

\- Jupyter Notebook



\## Dataset



Retail Loan portfolio derived from publicly available Lending Club data (2007–2020Q3), structured into an enterprise-style schema for PD modelling simulation.



\## Output Artifacts



\- risk\_data\_framework.db

&nbsp;   - data\_quality\_logs

&nbsp;   - processed\_loan\_data

&nbsp;   - modelling\_dataset



\- modelling\_dataset.csv



\## Impact Simulation



\- Detected and resolved data defects impacting ~9% of employment records

\- Corrected financial sign inconsistencies affecting ~3% of income data

\- Automated anomaly detection for extreme loan exposure

\- Standardized validation and reduced manual preprocessing effort



---



This project demonstrates applied data governance, risk analytics understanding, and production-style data pipeline design suitable for financial services environments.



