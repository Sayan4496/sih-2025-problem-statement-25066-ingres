-- INGRES Groundwater ChatBOT Database Schema
-- PostgreSQL database schema for groundwater data management

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "postgis";

-- Create database (run this separately)
-- CREATE DATABASE ingres_groundwater;

-- Users table for authentication
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'public' CHECK (role IN ('public', 'admin', 'policy_maker', 'researcher')),
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP WITH TIME ZONE
);

-- Groundwater monitoring stations
CREATE TABLE groundwater_stations (
    id SERIAL PRIMARY KEY,
    station_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    block VARCHAR(100),
    village VARCHAR(100),
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    location GEOMETRY(POINT, 4326),
    elevation DECIMAL(8, 2),
    station_type VARCHAR(50), -- observation, piezometer, etc.
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Groundwater measurement data
CREATE TABLE groundwater_measurements (
    id SERIAL PRIMARY KEY,
    station_id INTEGER REFERENCES groundwater_stations(id),
    measurement_date TIMESTAMP WITH TIME ZONE NOT NULL,
    water_level DECIMAL(8, 2), -- meters below ground level
    water_level_quality VARCHAR(20), -- good, fair, poor
    ph DECIMAL(4, 2),
    electrical_conductivity DECIMAL(8, 2), -- microsiemens/cm
    total_dissolved_solids DECIMAL(8, 2), -- mg/L
    chloride DECIMAL(8, 2), -- mg/L
    fluoride DECIMAL(8, 2), -- mg/L
    nitrate DECIMAL(8, 2), -- mg/L
    arsenic DECIMAL(8, 2), -- mg/L
    iron DECIMAL(8, 2), -- mg/L
    temperature DECIMAL(5, 2), -- celsius
    turbidity DECIMAL(8, 2), -- NTU
    data_source VARCHAR(100), -- CGWB, State Board, etc.
    data_quality VARCHAR(20), -- verified, unverified
    remarks TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Groundwater recharge data
CREATE TABLE groundwater_recharge (
    id SERIAL PRIMARY KEY,
    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    block VARCHAR(100),
    year INTEGER NOT NULL,
    monsoon_recharge DECIMAL(12, 2), -- MCM
    non_monsoon_recharge DECIMAL(12, 2), -- MCM
    total_recharge DECIMAL(12, 2), -- MCM
    recharge_from_rainfall DECIMAL(12, 2), -- MCM
    recharge_from_canals DECIMAL(12, 2), -- MCM
    recharge_from_tanks DECIMAL(12, 2), -- MCM
    recharge_from_other_sources DECIMAL(12, 2), -- MCM
    data_source VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Groundwater extraction data
CREATE TABLE groundwater_extraction (
    id SERIAL PRIMARY KEY,
    state VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    block VARCHAR(100),
    year INTEGER NOT NULL,
    domestic_extraction DECIMAL(12, 2), -- MCM
    industrial_extraction DECIMAL(12, 2), -- MCM
    irrigation_extraction DECIMAL(12, 2), -- MCM
    total_extraction DECIMAL(12, 2), -- MCM
    number_of_wells INTEGER,
    number_of_tubewells INTEGER,
    data_source VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Chat sessions
CREATE TABLE chat_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    session_id VARCHAR(100) UNIQUE NOT NULL,
    language VARCHAR(10) DEFAULT 'en',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Chat messages
CREATE TABLE chat_messages (
    id SERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES chat_sessions(id),
    message_type VARCHAR(20) NOT NULL CHECK (message_type IN ('user', 'bot', 'system')),
    content TEXT NOT NULL,
    language VARCHAR(10) DEFAULT 'en',
    intent VARCHAR(50),
    entities JSONB,
    confidence VARCHAR(10),
    visualization_data JSONB,
    response_time VARCHAR(20),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Data import logs
CREATE TABLE data_import_logs (
    id SERIAL PRIMARY KEY,
    import_type VARCHAR(50) NOT NULL, -- stations, measurements, recharge, extraction
    file_name VARCHAR(255),
    records_imported INTEGER DEFAULT 0,
    records_failed INTEGER DEFAULT 0,
    import_status VARCHAR(20) DEFAULT 'pending', -- pending, success, failed
    error_details TEXT,
    imported_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- System logs
CREATE TABLE system_logs (
    id SERIAL PRIMARY KEY,
    log_level VARCHAR(20) NOT NULL, -- INFO, WARNING, ERROR, DEBUG
    message TEXT NOT NULL,
    module VARCHAR(100),
    user_id INTEGER REFERENCES users(id),
    session_id VARCHAR(100),
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX idx_groundwater_stations_location ON groundwater_stations USING GIST (location);
CREATE INDEX idx_groundwater_stations_state_district ON groundwater_stations (state, district);
CREATE INDEX idx_groundwater_stations_active ON groundwater_stations (is_active);

CREATE INDEX idx_groundwater_measurements_date ON groundwater_measurements (measurement_date);
CREATE INDEX idx_groundwater_measurements_station_date ON groundwater_measurements (station_id, measurement_date);
CREATE INDEX idx_groundwater_measurements_water_level ON groundwater_measurements (water_level);

CREATE INDEX idx_groundwater_recharge_state_district_year ON groundwater_recharge (state, district, year);
CREATE INDEX idx_groundwater_recharge_year ON groundwater_recharge (year);

CREATE INDEX idx_groundwater_extraction_state_district_year ON groundwater_extraction (state, district, year);
CREATE INDEX idx_groundwater_extraction_year ON groundwater_extraction (year);

CREATE INDEX idx_chat_sessions_user_id ON chat_sessions (user_id);
CREATE INDEX idx_chat_sessions_session_id ON chat_sessions (session_id);
CREATE INDEX idx_chat_sessions_active ON chat_sessions (is_active);

CREATE INDEX idx_chat_messages_session_id ON chat_messages (session_id);
CREATE INDEX idx_chat_messages_created_at ON chat_messages (created_at);
CREATE INDEX idx_chat_messages_intent ON chat_messages (intent);

CREATE INDEX idx_system_logs_level ON system_logs (log_level);
CREATE INDEX idx_system_logs_created_at ON system_logs (created_at);
CREATE INDEX idx_system_logs_module ON system_logs (module);

-- Create triggers for updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_groundwater_stations_updated_at BEFORE UPDATE ON groundwater_stations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_groundwater_measurements_updated_at BEFORE UPDATE ON groundwater_measurements
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_groundwater_recharge_updated_at BEFORE UPDATE ON groundwater_recharge
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_groundwater_extraction_updated_at BEFORE UPDATE ON groundwater_extraction
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_chat_sessions_updated_at BEFORE UPDATE ON chat_sessions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create views for common queries
CREATE VIEW v_groundwater_summary AS
SELECT 
    s.state,
    s.district,
    COUNT(DISTINCT s.id) as total_stations,
    COUNT(DISTINCT m.id) as total_measurements,
    AVG(m.water_level) as avg_water_level,
    AVG(m.ph) as avg_ph,
    AVG(m.total_dissolved_solids) as avg_tds,
    MAX(m.measurement_date) as latest_measurement
FROM groundwater_stations s
LEFT JOIN groundwater_measurements m ON s.id = m.station_id
WHERE s.is_active = TRUE
GROUP BY s.state, s.district;

CREATE VIEW v_recharge_extraction_balance AS
SELECT 
    r.state,
    r.district,
    r.year,
    r.total_recharge,
    e.total_extraction,
    (r.total_recharge - e.total_extraction) as balance,
    CASE 
        WHEN (r.total_recharge - e.total_extraction) >= 0 THEN 'Sustainable'
        ELSE 'Over-extracted'
    END as sustainability_status
FROM groundwater_recharge r
LEFT JOIN groundwater_extraction e ON r.state = e.state 
    AND r.district = e.district 
    AND r.year = e.year;

-- Insert sample data
INSERT INTO users (email, username, hashed_password, full_name, role, is_active, is_verified) VALUES
('admin@ingres.gov.in', 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8Kz8KzK', 'System Administrator', 'admin', TRUE, TRUE),
('researcher@ingres.gov.in', 'researcher', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8Kz8KzK', 'Research Scientist', 'researcher', TRUE, TRUE);

-- Sample groundwater stations
INSERT INTO groundwater_stations (station_id, name, state, district, block, village, latitude, longitude, elevation, station_type) VALUES
('GW001', 'Punjab Monitoring Station 1', 'Punjab', 'Amritsar', 'Amritsar-I', 'Ranjit Avenue', 31.6340, 74.8723, 234.5, 'observation'),
('GW002', 'Punjab Monitoring Station 2', 'Punjab', 'Ludhiana', 'Ludhiana-I', 'Civil Lines', 30.9010, 75.8573, 247.8, 'piezometer'),
('GW003', 'Maharashtra Monitoring Station 1', 'Maharashtra', 'Mumbai', 'Mumbai City', 'Fort', 18.9220, 72.8347, 11.0, 'observation'),
('GW004', 'Karnataka Monitoring Station 1', 'Karnataka', 'Bangalore', 'Bangalore North', 'Hebbal', 13.0359, 77.5970, 920.0, 'observation'),
('GW005', 'Rajasthan Monitoring Station 1', 'Rajasthan', 'Jaipur', 'Jaipur', 'Civil Lines', 26.9124, 75.7873, 431.0, 'observation');

-- Sample measurements
INSERT INTO groundwater_measurements (station_id, measurement_date, water_level, water_level_quality, ph, electrical_conductivity, total_dissolved_solids, chloride, fluoride, nitrate, arsenic, iron, temperature, turbidity, data_source, data_quality) VALUES
(1, '2023-01-15 10:00:00', 5.2, 'good', 7.2, 450.0, 320.0, 45.0, 0.8, 12.0, 0.01, 0.3, 25.0, 2.1, 'CGWB', 'verified'),
(1, '2023-02-15 10:00:00', 5.8, 'good', 7.1, 460.0, 325.0, 47.0, 0.9, 13.0, 0.01, 0.3, 26.0, 2.0, 'CGWB', 'verified'),
(1, '2023-03-15 10:00:00', 6.1, 'fair', 7.0, 480.0, 340.0, 50.0, 1.0, 15.0, 0.02, 0.4, 28.0, 2.2, 'CGWB', 'verified'),
(2, '2023-01-15 10:00:00', 4.8, 'good', 7.3, 420.0, 300.0, 40.0, 0.7, 10.0, 0.01, 0.2, 24.0, 1.8, 'CGWB', 'verified'),
(2, '2023-02-15 10:00:00', 5.2, 'good', 7.2, 430.0, 305.0, 42.0, 0.8, 11.0, 0.01, 0.2, 25.0, 1.9, 'CGWB', 'verified');

-- Sample recharge data
INSERT INTO groundwater_recharge (state, district, block, year, monsoon_recharge, non_monsoon_recharge, total_recharge, recharge_from_rainfall, recharge_from_canals, recharge_from_tanks, recharge_from_other_sources, data_source) VALUES
('Punjab', 'Amritsar', 'Amritsar-I', 2023, 1250.5, 320.8, 1571.3, 1200.0, 200.0, 150.0, 21.3, 'CGWB'),
('Punjab', 'Ludhiana', 'Ludhiana-I', 2023, 1180.2, 280.5, 1460.7, 1100.0, 180.0, 120.0, 60.7, 'CGWB'),
('Maharashtra', 'Mumbai', 'Mumbai City', 2023, 850.3, 150.2, 1000.5, 800.0, 100.0, 80.0, 20.5, 'CGWB'),
('Karnataka', 'Bangalore', 'Bangalore North', 2023, 920.8, 200.3, 1121.1, 900.0, 120.0, 90.0, 11.1, 'CGWB'),
('Rajasthan', 'Jaipur', 'Jaipur', 2023, 680.5, 120.8, 801.3, 650.0, 80.0, 60.0, 11.3, 'CGWB');

-- Sample extraction data
INSERT INTO groundwater_extraction (state, district, block, year, domestic_extraction, industrial_extraction, irrigation_extraction, total_extraction, number_of_wells, number_of_tubewells, data_source) VALUES
('Punjab', 'Amritsar', 'Amritsar-I', 2023, 45.2, 25.8, 1200.5, 1271.5, 1250, 850, 'CGWB'),
('Punjab', 'Ludhiana', 'Ludhiana-I', 2023, 52.3, 35.2, 1350.8, 1438.3, 1400, 920, 'CGWB'),
('Maharashtra', 'Mumbai', 'Mumbai City', 2023, 180.5, 95.2, 450.3, 726.0, 800, 600, 'CGWB'),
('Karnataka', 'Bangalore', 'Bangalore North', 2023, 95.8, 45.3, 680.2, 821.3, 900, 650, 'CGWB'),
('Rajasthan', 'Jaipur', 'Jaipur', 2023, 35.2, 20.5, 520.8, 576.5, 600, 400, 'CGWB');

-- Update location geometry for stations
UPDATE groundwater_stations SET location = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326) WHERE location IS NULL;
