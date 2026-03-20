import csv
import random
import datetime

# Mock Clinical Trial Data Generator
# Simulates messy data commonly encountered in real-world EHR or EDC (Electronic Data Capture) systems.

NUM_RECORDS = 500

def generate_messy_date(start_date, end_date):
    if random.random() < 0.05:
        return "" # 5% chance of missing date
    
    delta = end_date - start_date
    random_days = random.randrange(delta.days)
    date_val = start_date + datetime.timedelta(days=random_days)
    
    # 10% chance to return in a weird format instead of YYYY-MM-DD
    if random.random() < 0.1:
        return date_val.strftime("%m/%d/%y")
        
    return date_val.strftime("%Y-%m-%d")

def generate_messy_bp():
    sys = random.randint(90, 160)
    dia = random.randint(60, 100)
    
    val = f"{sys}/{dia}"
    rand = random.random()
    if rand < 0.05:
        return "" # Missing
    elif rand < 0.15:
        return f"{val} mmHg" # Messy unit included
    return val

def generate_messy_hr():
    if random.random() < 0.05:
        return ""
    
    if random.random() < 0.02:
        return random.choice([999, -10]) # Impossible values
        
    return random.randint(55, 120)

def generate_data():
    headers = ["patient_id", "site_id", "visit_date", "heart_rate", "blood_pressure", "consent_signed_date"]
    
    start_date = datetime.date(2024, 1, 1)
    end_date = datetime.date(2025, 3, 1)
    
    records = []
    
    # Generate patients
    for patient_num in range(1, NUM_RECORDS + 1):
        # 1% chance to duplicate a patient
        patient_id = f"SUB-{patient_num:04d}"
        if random.random() < 0.01 and records:
            patient_id = random.choice(records)["patient_id"]
            
        site_id = f"SITE-{random.randint(1, 5):02d}"
        
        visit_date = generate_messy_date(start_date, end_date)
        hr = generate_messy_hr()
        bp = generate_messy_bp()
        
        # Consent
        if random.random() < 0.08:
            consent = "" # forgot to log consent
        else:
            consent = start_date.strftime("%Y-%m-%d")
            
        records.append({
            "patient_id": patient_id,
            "site_id": site_id,
            "visit_date": visit_date,
            "heart_rate": hr,
            "blood_pressure": bp,
            "consent_signed_date": consent
        })
        
    with open('raw_clinical_data.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(records)

    print(f"Successfully generated {len(records)} mock records into raw_clinical_data.csv")
    print("This dataset includes deliberate anomalies for ETL testing.")

if __name__ == "__main__":
    generate_data()
