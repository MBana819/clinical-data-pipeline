from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import pandas as pd
import json

app = FastAPI(title="Clinical Data Pipeline API")

# Allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In a real app, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = "clinical_data.db"
ERROR_LOG_PATH = "validation_errors.csv"

@app.get("/api/metrics")
def get_metrics():
    try:
        # Get count of valid records
        conn = sqlite3.connect(DB_PATH)
        curr = conn.cursor()
        curr.execute("SELECT COUNT(*) FROM clinical_visits")
        valid_count = curr.fetchone()[0]
        conn.close()
    except Exception:
        valid_count = 0

    try:
        # Get count of errors
        df_errors = pd.read_csv(ERROR_LOG_PATH)
        error_count = len(df_errors)
    except FileNotFoundError:
        error_count = 0

    total_records = valid_count + error_count
    success_rate = round((valid_count / total_records) * 100, 2) if total_records > 0 else 0

    return {
        "total_processed": total_records,
        "valid_records": valid_count,
        "error_records": error_count,
        "success_rate_percentage": success_rate
    }

@app.get("/api/errors")
def get_error_breakdown():
    try:
        df_errors = pd.read_csv(ERROR_LOG_PATH)
        # Split errors if multiple per row and count occurrences
        error_counts = {}
        for errors in df_errors['validation_errors'].dropna().astype(str):
            for e in errors.split(" | "):
                e = e.strip()
                error_counts[e] = error_counts.get(e, 0) + 1
                
        return {"error_breakdown": error_counts}
    except FileNotFoundError:
        return {"error_breakdown": {}}

@app.get("/api/recent")
def get_recent_valid_data():
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM clinical_visits LIMIT 10", conn)
        conn.close()
        return json.loads(df.to_json(orient='records'))
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
