-- Drop tables if they exist (fresh start)
DROP TABLE IF EXISTS query_history CASCADE;
DROP TABLE IF EXISTS observations CASCADE;
DROP TABLE IF EXISTS medications CASCADE;
DROP TABLE IF EXISTS conditions CASCADE;
DROP TABLE IF EXISTS encounters CASCADE;
DROP TABLE IF EXISTS patients CASCADE;

-- Patients table
CREATE TABLE patients (
    patient_id VARCHAR(100) PRIMARY KEY,
    birth_date DATE,
    death_date DATE,
    ssn VARCHAR(11),
    drivers VARCHAR(50),
    passport VARCHAR(50),
    prefix VARCHAR(10),
    first_name VARCHAR(100),
    middle_name VARCHAR(100),
    last_name VARCHAR(100),
    suffix VARCHAR(10),
    maiden_name VARCHAR(100),
    marital_status VARCHAR(1),
    race VARCHAR(50),
    ethnicity VARCHAR(50),
    gender VARCHAR(1),
    birthplace VARCHAR(200),
    address VARCHAR(200),
    city VARCHAR(100),
    state VARCHAR(50),  -- Changed from VARCHAR(2) to VARCHAR(50)
    county VARCHAR(100),
    fips VARCHAR(10),
    zip VARCHAR(10),
    latitude DECIMAL(10, 6),
    longitude DECIMAL(10, 6),
    healthcare_expenses DECIMAL(12, 2),
    healthcare_coverage DECIMAL(12, 2),
    income INTEGER
);

-- Encounters table
CREATE TABLE encounters (
    encounter_id VARCHAR(100) PRIMARY KEY,
    patient_id VARCHAR(100) REFERENCES patients(patient_id),
    encounter_date TIMESTAMP,
    encounter_class VARCHAR(50),
    encounter_type VARCHAR(100),
    provider VARCHAR(100),
    organization VARCHAR(100),
    payer VARCHAR(100),
    encounter_cost DECIMAL(10, 2),
    payer_coverage DECIMAL(10, 2),
    reason_code VARCHAR(50),
    reason_description TEXT
);

-- Conditions table
CREATE TABLE conditions (
    condition_id SERIAL PRIMARY KEY,
    patient_id VARCHAR(100) REFERENCES patients(patient_id),
    encounter_id VARCHAR(100) REFERENCES encounters(encounter_id),
    condition_code VARCHAR(50),
    condition_description TEXT,
    onset_date DATE,
    resolved_date DATE
);

-- Medications table
CREATE TABLE medications (
    medication_id SERIAL PRIMARY KEY,
    patient_id VARCHAR(100) REFERENCES patients(patient_id),
    encounter_id VARCHAR(100) REFERENCES encounters(encounter_id),
    medication_code VARCHAR(50),
    medication_description TEXT,
    start_date DATE,
    stop_date DATE,
    payer VARCHAR(100),
    base_cost DECIMAL(10, 2),
    payer_coverage DECIMAL(10, 2),
    dispenses INTEGER,
    total_cost DECIMAL(10, 2),
    reason_code VARCHAR(50),
    reason_description TEXT
);

-- Observations table
CREATE TABLE observations (
    observation_id SERIAL PRIMARY KEY,
    patient_id VARCHAR(100) REFERENCES patients(patient_id),
    encounter_id VARCHAR(100) REFERENCES encounters(encounter_id),
    observation_date TIMESTAMP,
    observation_code VARCHAR(50),
    observation_description TEXT,
    value DECIMAL(12, 4),
    units VARCHAR(50),
    observation_type VARCHAR(50)
);

-- Query history table
CREATE TABLE query_history (
    history_id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    query_text TEXT NOT NULL,
    generated_sql TEXT,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    result_count INTEGER,
    execution_time_ms INTEGER,
    success BOOLEAN DEFAULT TRUE,
    error_message TEXT
);

-- Create indexes for better performance
CREATE INDEX idx_patient_dob ON patients(birth_date);
CREATE INDEX idx_patient_gender ON patients(gender);
CREATE INDEX idx_encounter_date ON encounters(encounter_date);
CREATE INDEX idx_encounter_patient ON encounters(patient_id);
CREATE INDEX idx_condition_patient ON conditions(patient_id);
CREATE INDEX idx_condition_code ON conditions(condition_code);
CREATE INDEX idx_medication_patient ON medications(patient_id);
CREATE INDEX idx_observation_patient ON observations(patient_id);
CREATE INDEX idx_observation_code ON observations(observation_code);
CREATE INDEX idx_query_history_user ON query_history(user_id);
CREATE INDEX idx_query_history_date ON query_history(executed_at DESC);