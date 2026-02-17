import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime

# ==============================
# CONFIGURATION
# ==============================

DATA_PATH = r"../Dataset/Loan_status_2007-2020Q3.gzip"
DB_PATH = r"../Dataset/risk_data_framework.db"
DQ_MODE = "auto_fix"  # options: "fail" or "auto_fix"
NULL_THRESHOLD = 5


# ==============================
# LOAD DATA
# ==============================

print("Loading dataset...")
df = pd.read_csv(DATA_PATH, low_memory=False, nrows=300000)

# Keep only resolved loans
df = df[df["loan_status"].isin(["Fully Paid", "Charged Off"])]

# Create binary target
df["default_flag"] = df["loan_status"].apply(
    lambda x: 1 if x == "Charged Off" else 0
)

# Select required columns
required_columns = [
    "id", "loan_amnt", "term", "int_rate",
    "emp_length", "home_ownership",
    "annual_inc", "dti", "open_acc",
    "total_acc", "delinq_2yrs",
    "purpose", "fico_range_low", "fico_range_high"
]

df = df[required_columns + ["default_flag"]].copy()

# Rename columns
df = df.rename(columns={
    "id": "customer_id",
    "loan_amnt": "loan_amount",
    "term": "loan_tenure",
    "int_rate": "interest_rate",
    "emp_length": "employment_length",
    "annual_inc": "annual_income",
    "dti": "dti_ratio",
    "open_acc": "open_accounts",
    "total_acc": "total_accounts",
    "delinq_2yrs": "previous_delinquencies",
    "fico_range_low": "fico_low",
    "fico_range_high": "fico_high"
})

# ==============================
# DATA STANDARDIZATION
# ==============================

# Interest rate
df["interest_rate"] = df["interest_rate"].str.replace("%", "", regex=False).astype(float)

# Loan tenure
df["loan_tenure"] = df["loan_tenure"].str.extract("(\d+)").astype(int)

# Employment length
df["employment_length"] = (
    df["employment_length"]
    .str.replace("years", "", regex=False)
    .str.replace("year", "", regex=False)
    .str.replace("+", "", regex=False)
    .str.replace("< 1", "0", regex=False)
    .str.strip()
)
df["employment_length"] = pd.to_numeric(df["employment_length"], errors="coerce")

# Credit score
df["credit_score"] = (df["fico_low"] + df["fico_high"]) / 2
df = df.drop(columns=["fico_low", "fico_high"])


# ==============================
# DATA QUALITY CHECKS
# ==============================

def generate_dq_report(df):
    report = []

    null_percent = df.isnull().mean() * 100
    null_violations = null_percent[null_percent > NULL_THRESHOLD]

    for col, pct in null_violations.items():
        report.append({
            "check_type": "Null Threshold",
            "column": col,
            "violation_count": int(df[col].isnull().sum()),
            "violation_percent": round(pct, 2),
            "severity": "High" if pct > 10 else "Medium"
        })

    neg_count = (df["annual_income"] < 0).sum()
    neg_percent = (df["annual_income"] < 0).mean() * 100

    if neg_count > 0:
        report.append({
            "check_type": "Negative Value",
            "column": "annual_income",
            "violation_count": int(neg_count),
            "violation_percent": round(neg_percent, 2),
            "severity": "Medium"
        })

    ratio_violation = df["loan_amount"] > (10 * df["annual_income"].abs())
    ratio_count = ratio_violation.sum()
    ratio_percent = ratio_violation.mean() * 100

    if ratio_count > 0:
        report.append({
            "check_type": "Anomaly",
            "column": "loan_amount",
            "violation_count": int(ratio_count),
            "violation_percent": round(ratio_percent, 2),
            "severity": "Medium"
        })

    return pd.DataFrame(report)


dq_report = generate_dq_report(df)
print("DQ Report:\n", dq_report)


# ==============================
# DQ HANDLING
# ==============================

if DQ_MODE == "auto_fix":

    # Fix employment length
    median_emp = df["employment_length"].median()
    df["employment_length"] = df["employment_length"].fillna(median_emp)

    # Fix negative income
    df["annual_income"] = df["annual_income"].abs()

    # Cap loan amount
    violation_mask = df["loan_amount"] > (10 * df["annual_income"])
    df.loc[violation_mask, "loan_amount"] = (
        10 * df.loc[violation_mask, "annual_income"]
    )


# ==============================
# SAVE TO SQL
# ==============================

print("Saving to database...")
conn = sqlite3.connect(DB_PATH)

df.to_sql("processed_loan_data", conn, if_exists="replace", index=False)

modelling_columns = [
    "loan_amount", "loan_tenure", "interest_rate",
    "employment_length", "annual_income", "dti_ratio",
    "open_accounts", "total_accounts",
    "previous_delinquencies", "credit_score",
    "default_flag"
]

df_model = df[modelling_columns].copy()

df_model.to_sql("modelling_dataset", conn, if_exists="replace", index=False)

conn.commit()
conn.close()

print("Pipeline execution completed successfully.")
