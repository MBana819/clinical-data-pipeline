import pandas as pd
import sqlite3
import re
from datetime import datetime

# ==========================================
# Clinical Data ETL & Quality Control Pipeline
# Demonstrates: Data Extraction, Validation, Transformation, Loading (SQLite), and Auditing
# ==========================================

DB_PATH = "clinical_data.db"
ERROR_LOG_PATH = "validation_errors.csv"
RAW_DATA_PATH = "raw_clinical_data.csv"

def is_valid_date(date_str):
    if pd.isna(date_str) or not date_str:
        return False
    # Check if it strictly follows YYYY-MM-DD
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(date_str)):
        return False
    try:
        datetime.strptime(str(date_str), "%Y-%m-%d")
        return True
    except ValueError:
        return False

def is_valid_bp(bp_str):
    if pd.isna(bp_str) or not bp_str:
        return False
    # Validate format XXX/XX without trailing 'mmHg' or alphabetical chars
    if not re.match(r"^\d{2,3}\/\d{2,3}$", str(bp_str)):
        return False
    return True

def run_etl():
    print("Beginning ETL Pipeline Initialization...")
    
    # 1. EXTRACT
    try:
        df = pd.read_csv(RAW_DATA_PATH)
        print(f"Extracted {len(df)} records from {RAW_DATA_PATH}")
    except FileNotFoundError:
        print(f"Error: Could not find {RAW_DATA_PATH}. Please run mock_generator.py first.")
        return

    # Initialize error tracking
    error_records = []
    valid_records = []
    
    # Track duplicates
    seen_patients = set()

    # 2. TRANSFORM & VALIDATE (Quality Control SOPs)
    # We iterate row by row to thoroughly log specifically *which* validation failed for auditing.
    for index, row in df.iterrows():
        errors = []
        
        # Rule 1: Patient ID Uniqueness
        pid = row['patient_id']
        if pd.isna(pid) or not str(pid).startswith('SUB-'):
            errors.append("Invalid Patient ID Format")
        elif pid in seen_patients:
            errors.append("Duplicate Patient ID Detected")
        else:
            seen_patients.add(pid)
            
        # Rule 2: Valid Visit Date
        if not is_valid_date(row['visit_date']):
            errors.append("Invalid or Missing Visit Date")
            
        # Rule 3: Heart Rate bounded limits (40 - 200 bpm)
        try:
            hr = float(row['heart_rate'])
            if pd.isna(hr) or hr < 40 or hr > 200:
                errors.append("Heart Rate Out of Biological Bounds")
        except ValueError:
            errors.append("Heart Rate is not numeric")
            
        # Rule 4: Blood Pressure Format
        if not is_valid_bp(row['blood_pressure']):
            # Attempt to auto-correct
            bp_val = str(row['blood_pressure']).replace(" mmHg", "").strip()
            if is_valid_bp(bp_val):
                row['blood_pressure'] = bp_val # Corrected!
            else:
                errors.append("Invalid Blood Pressure Format")
                
        # Route the record
        if errors:
            row['validation_errors'] = " | ".join(errors)
            error_records.append(row)
        else:
            valid_records.append(row)

    print(f"Transformation Complete: {len(valid_records)} Valid Records, {len(error_records)} Error Records")

    # 3. LOAD (SQLite)
    df_valid = pd.DataFrame(valid_records)
    
    conn = sqlite3.connect(DB_PATH)
    # Drop existing table for pipeline idempotency
    df_valid.to_sql("clinical_visits", conn, if_exists="replace", index=False)
    conn.close()
    
    print(f"Loaded {len(df_valid)} cleaned records into {DB_PATH}[clinical_visits]")
    
    # 4. AUDIT (Write error log)
    if error_records:
        df_errors = pd.DataFrame(error_records)
        df_errors.to_csv(ERROR_LOG_PATH, index=False)
        print(f"Exported {len(df_errors)} flagged anomalies to {ERROR_LOG_PATH} for manual review.")

if __name__ == "__main__":
    run_etl()
