# Clinical Quality Data Pipeline & Operations Dashboard

This project is a realistic simulation of an end-to-end **Data Integration and Quality Control Pipeline** commonly required in Health Tech, Clinical Data Management, and SaaS Implementation workflows. 

It highlights a full-stack capability to not only parse, sanitize, and manage complex datasets but also to visually expose key performance indicators (KPIs) through a modern, reactive interface.

## 🚀 Architecture Overview

1. **Mock Data Generator** (`backend/mock_generator.py`)
   - Automatically generates a randomized 500-patient dataset mimicking messy EDC (Electronic Data Capture) systems.
   - Intentionally introduces missing visit dates, out-of-range heart rates, and duplicate Subject IDs to simulate real-world data ingestion anomalies.

2. **Core ETL Pipeline** (`backend/etl_pipeline.py`)
   - **Extract:** Ingests the messy CSV using `pandas`.
   - **Transform:** Applies rigorous Quality Control (QC) logical rules:
     - ISO-8601 Date Parsing
     - Biological bounds checking (Heart Rate) / Regex Format Enforcement (Blood Pressure)
     - Referential integrity checks (Duplicate ID trapping)
   - **Load:** Successfully validated records are written transactionally to a local `sqlite3` database (`clinical_data.db`).
   - **Audit:** Any flagged record is appended with its specific failure reason and segmented out into an audit trail (`validation_errors.csv`) for manual review.

3. **REST API** (`backend/api.py`)
   - Uses **FastAPI** to securely expose the SQLite database and CSV error logs via clean API endpoints (`/api/metrics`, `/api/errors`, `/api/recent`).

4. **Monitoring Dashboard** (`frontend/`)
   - A single-page **React (Vite)** application.
   - Built with deep, modern glassmorphism UI principles (pure CSS).
   - Utilizes **Recharts** to visualize real-time pipeline telemetry, giving cross-functional teams immediate visibility into "Launch Support" metrics (e.g., Error Rates, Top Anomaly Categories).

---

## 💻 Tech Stack highlight
- **Python:** `pandas`, `sqlite3`, `FastAPI`, `uvicorn` (ETL Scripting, DB Routing)
- **Frontend Core:** `React` (Hooks, Component Design), JS (ES6)
- **Data Visualization:** `Recharts`, `Axios`
- **Methodologies Simulated:** Client Onboarding, SaaS Data Mapping, SOC2/Internal Auditing, Workflow Optimization.

---

## 🛠️ Quick Start Guide

### 1. Run the Backend (Python)
Ensure Python 3.9+ is installed.
```bash
cd backend
pip install pandas fastapi uvicorn

# 1. Generate the initial messy data
python mock_generator.py

# 2. Run the ETL Pipeline to clean data and build SQLite DB
python etl_pipeline.py

# 3. Start the FastAPI Server
python -m uvicorn api:app --reload
```

### 2. Run the Dashboard (React)
Open a separate terminal window and ensure Node.js is installed.
```bash
cd frontend
npm install
npm run dev
```

Navigate to `http://localhost:5173` in your browser to view the live dashboard!

---
*Created by Matthew Banaszewski*
