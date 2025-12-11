import pandas as pd
from sqlalchemy import create_engine, text
import os

# Database configuration
DATABASE_URL = "postgresql://healthcare_admin:HealthPass123!@localhost:5432/healthcare_database"
engine = create_engine(DATABASE_URL, echo=False)

# Path to Synthea CSV files

SYNTHEA_PATH = r"C:\\Users\\DELL\\Downloads\\healthcare-nlq-system-v2\\synthea\\output\\csv"

def load_patients():
    """Load patients data"""
    print("\n📊 Loading PATIENTS...")
    
    df = pd.read_csv(f'{SYNTHEA_PATH}/patients.csv')
    print(f"   Found {len(df)} patients in CSV")
    
    with engine.begin() as conn:
        for idx, row in df.iterrows():
            conn.execute(text("""
                INSERT INTO patients (
                    patient_id, birth_date, death_date, ssn, drivers, passport,
                    prefix, first_name, middle_name, last_name, suffix, maiden_name,
                    marital_status, race, ethnicity, gender, birthplace, address,
                    city, state, county, fips, zip, latitude, longitude,
                    healthcare_expenses, healthcare_coverage, income
                ) VALUES (
                    :patient_id, :birth_date, :death_date, :ssn, :drivers, :passport,
                    :prefix, :first_name, :middle_name, :last_name, :suffix, :maiden_name,
                    :marital_status, :race, :ethnicity, :gender, :birthplace, :address,
                    :city, :state, :county, :fips, :zip, :latitude, :longitude,
                    :healthcare_expenses, :healthcare_coverage, :income
                )
            """), {
                'patient_id': str(row['Id']),
                'birth_date': pd.to_datetime(row['BIRTHDATE']).date() if pd.notna(row['BIRTHDATE']) else None,
                'death_date': pd.to_datetime(row['DEATHDATE'], errors='coerce').date() if pd.notna(row.get('DEATHDATE')) else None,
                'ssn': str(row['SSN']) if pd.notna(row.get('SSN')) else None,
                'drivers': str(row['DRIVERS']) if pd.notna(row.get('DRIVERS')) else None,
                'passport': str(row['PASSPORT']) if pd.notna(row.get('PASSPORT')) else None,
                'prefix': str(row['PREFIX']) if pd.notna(row.get('PREFIX')) else None,
                'first_name': str(row['FIRST']),
                'middle_name': str(row['MIDDLE']) if pd.notna(row.get('MIDDLE')) else None,
                'last_name': str(row['LAST']),
                'suffix': str(row['SUFFIX']) if pd.notna(row.get('SUFFIX')) else None,
                'maiden_name': str(row['MAIDEN']) if pd.notna(row.get('MAIDEN')) else None,
                'marital_status': str(row['MARITAL']) if pd.notna(row.get('MARITAL')) else None,
                'race': str(row['RACE']) if pd.notna(row.get('RACE')) else None,
                'ethnicity': str(row['ETHNICITY']) if pd.notna(row.get('ETHNICITY')) else None,
                'gender': str(row['GENDER']),
                'birthplace': str(row['BIRTHPLACE']) if pd.notna(row.get('BIRTHPLACE')) else None,
                'address': str(row['ADDRESS']) if pd.notna(row.get('ADDRESS')) else None,
                'city': str(row['CITY']) if pd.notna(row.get('CITY')) else None,
                'state': str(row['STATE']),
                'county': str(row['COUNTY']) if pd.notna(row.get('COUNTY')) else None,
                'fips': str(row['FIPS']) if pd.notna(row.get('FIPS')) else None,
                'zip': str(row['ZIP']) if pd.notna(row.get('ZIP')) else None,
                'latitude': float(row['LAT']) if pd.notna(row.get('LAT')) else None,
                'longitude': float(row['LON']) if pd.notna(row.get('LON')) else None,
                'healthcare_expenses': float(row['HEALTHCARE_EXPENSES']) if pd.notna(row.get('HEALTHCARE_EXPENSES')) else None,
                'healthcare_coverage': float(row['HEALTHCARE_COVERAGE']) if pd.notna(row.get('HEALTHCARE_COVERAGE')) else None,
                'income': int(row['INCOME']) if pd.notna(row.get('INCOME')) else None
            })
    
    # Verify
    with engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM patients"))
        count = result.scalar()
        print(f"   ✅ Loaded {count} patients")

def load_encounters():
    """Load encounters data"""
    print("\n📊 Loading ENCOUNTERS...")
    
    df = pd.read_csv(f'{SYNTHEA_PATH}/encounters.csv')
    print(f"   Found {len(df)} encounters in CSV")
    
    with engine.begin() as conn:
        for idx, row in df.iterrows():
            conn.execute(text("""
                INSERT INTO encounters (
                    encounter_id, patient_id, encounter_date, encounter_class,
                    encounter_type, provider, organization, payer, encounter_cost,
                    payer_coverage, reason_code, reason_description
                ) VALUES (
                    :encounter_id, :patient_id, :encounter_date, :encounter_class,
                    :encounter_type, :provider, :organization, :payer, :encounter_cost,
                    :payer_coverage, :reason_code, :reason_description
                )
            """), {
                'encounter_id': str(row['Id']),
                'patient_id': str(row['PATIENT']),
                'encounter_date': pd.to_datetime(row['START']),
                'encounter_class': str(row['ENCOUNTERCLASS']) if pd.notna(row.get('ENCOUNTERCLASS')) else None,
                'encounter_type': str(row['DESCRIPTION']) if pd.notna(row.get('DESCRIPTION')) else None,
                'provider': str(row['PROVIDER']) if pd.notna(row.get('PROVIDER')) else None,
                'organization': str(row['ORGANIZATION']) if pd.notna(row.get('ORGANIZATION')) else None,
                'payer': str(row['PAYER']) if pd.notna(row.get('PAYER')) else None,
                'encounter_cost': float(row['BASE_ENCOUNTER_COST']) if pd.notna(row.get('BASE_ENCOUNTER_COST')) else None,
                'payer_coverage': float(row['PAYER_COVERAGE']) if pd.notna(row.get('PAYER_COVERAGE')) else None,
                'reason_code': str(row['REASONCODE']) if pd.notna(row.get('REASONCODE')) else None,
                'reason_description': str(row['REASONDESCRIPTION']) if pd.notna(row.get('REASONDESCRIPTION')) else None
            })
    
    # Verify
    with engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM encounters"))
        count = result.scalar()
        print(f"   ✅ Loaded {count} encounters")

def load_conditions():
    """Load conditions data"""
    print("\n📊 Loading CONDITIONS...")
    
    df = pd.read_csv(f'{SYNTHEA_PATH}/conditions.csv')
    print(f"   Found {len(df)} conditions in CSV")
    
    with engine.begin() as conn:
        for idx, row in df.iterrows():
            conn.execute(text("""
                INSERT INTO conditions (
                    patient_id, encounter_id, condition_code, condition_description,
                    onset_date, resolved_date
                ) VALUES (
                    :patient_id, :encounter_id, :condition_code, :condition_description,
                    :onset_date, :resolved_date
                )
            """), {
                'patient_id': str(row['PATIENT']),
                'encounter_id': str(row['ENCOUNTER']),
                'condition_code': str(row['CODE']) if pd.notna(row.get('CODE')) else None,
                'condition_description': str(row['DESCRIPTION']),
                'onset_date': pd.to_datetime(row['START']).date() if pd.notna(row['START']) else None,
                'resolved_date': pd.to_datetime(row['STOP'], errors='coerce').date() if pd.notna(row.get('STOP')) else None
            })
    
    # Verify
    with engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM conditions"))
        count = result.scalar()
        print(f"   ✅ Loaded {count} conditions")

def load_medications():
    """Load medications data"""
    print("\n📊 Loading MEDICATIONS...")
    
    df = pd.read_csv(f'{SYNTHEA_PATH}/medications.csv')
    print(f"   Found {len(df)} medications in CSV")
    
    with engine.begin() as conn:
        for idx, row in df.iterrows():
            conn.execute(text("""
                INSERT INTO medications (
                    patient_id, encounter_id, medication_code, medication_description,
                    start_date, stop_date, payer, base_cost, payer_coverage, dispenses,
                    total_cost, reason_code, reason_description
                ) VALUES (
                    :patient_id, :encounter_id, :medication_code, :medication_description,
                    :start_date, :stop_date, :payer, :base_cost, :payer_coverage, :dispenses,
                    :total_cost, :reason_code, :reason_description
                )
            """), {
                'patient_id': str(row['PATIENT']),
                'encounter_id': str(row['ENCOUNTER']),
                'medication_code': str(row['CODE']) if pd.notna(row.get('CODE')) else None,
                'medication_description': str(row['DESCRIPTION']),
                'start_date': pd.to_datetime(row['START']).date() if pd.notna(row['START']) else None,
                'stop_date': pd.to_datetime(row['STOP'], errors='coerce').date() if pd.notna(row.get('STOP')) else None,
                'payer': str(row['PAYER']) if pd.notna(row.get('PAYER')) else None,
                'base_cost': float(row['BASE_COST']) if pd.notna(row.get('BASE_COST')) else None,
                'payer_coverage': float(row['PAYER_COVERAGE']) if pd.notna(row.get('PAYER_COVERAGE')) else None,
                'dispenses': int(row['DISPENSES']) if pd.notna(row.get('DISPENSES')) else None,
                'total_cost': float(row['TOTALCOST']) if pd.notna(row.get('TOTALCOST')) else None,
                'reason_code': str(row['REASONCODE']) if pd.notna(row.get('REASONCODE')) else None,
                'reason_description': str(row['REASONDESCRIPTION']) if pd.notna(row.get('REASONDESCRIPTION')) else None
            })
    
    # Verify
    with engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM medications"))
        count = result.scalar()
        print(f"   ✅ Loaded {count} medications")

def load_observations():
    """Load observations data"""
    print("\n📊 Loading OBSERVATIONS...")
    
    df = pd.read_csv(f'{SYNTHEA_PATH}/observations.csv')
    print(f"   Found {len(df)} observations in CSV")
    
    # Filter out rows with null patient_id or encounter_id
    df_clean = df[df['PATIENT'].notna() & df['ENCOUNTER'].notna()].copy()
    print(f"   After filtering: {len(df_clean)} observations")
    
    # Convert VALUE to numeric, keeping only numeric values
    df_clean['VALUE_NUM'] = pd.to_numeric(df_clean['VALUE'], errors='coerce')
    
    with engine.begin() as conn:
        for idx, row in df_clean.iterrows():
            conn.execute(text("""
                INSERT INTO observations (
                    patient_id, encounter_id, observation_date, observation_code,
                    observation_description, value, units, observation_type
                ) VALUES (
                    :patient_id, :encounter_id, :observation_date, :observation_code,
                    :observation_description, :value, :units, :observation_type
                )
            """), {
                'patient_id': str(row['PATIENT']),
                'encounter_id': str(row['ENCOUNTER']),
                'observation_date': pd.to_datetime(row['DATE']),
                'observation_code': str(row['CODE']) if pd.notna(row.get('CODE')) else None,
                'observation_description': str(row['DESCRIPTION']),
                'value': float(row['VALUE_NUM']) if pd.notna(row['VALUE_NUM']) else None,
                'units': str(row['UNITS']) if pd.notna(row.get('UNITS')) else None,
                'observation_type': str(row['TYPE']) if pd.notna(row.get('TYPE')) else None
            })
    
    # Verify
    with engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM observations"))
        count = result.scalar()
        print(f"   ✅ Loaded {count} observations")

if __name__ == "__main__":
    print("=" * 60)
    print("🏥 HEALTHCARE DATA LOADER - PHASE 1")
    print("=" * 60)
    
    try:
        # Load data in correct order (respecting foreign keys)
        load_patients()
        load_encounters()
        load_conditions()
        load_medications()
        load_observations()
        
        print("\n" + "=" * 60)
        print("✅ ALL DATA LOADED SUCCESSFULLY!")
        print("=" * 60)
        
        # Final summary
        print("\n📊 FINAL DATA SUMMARY:")
        with engine.connect() as conn:
            for table in ['patients', 'encounters', 'conditions', 'medications', 'observations']:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.scalar()
                print(f"   {table.upper()}: {count:,} records")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        raise