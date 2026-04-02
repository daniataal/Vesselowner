-- Vessel Tracking Database Schema (PostgreSQL + PostGIS)

CREATE EXTENSION IF NOT EXISTS postgis;

-- 1. Static Reference Data

CREATE TABLE vessels (
    imo_number INT PRIMARY KEY,
    mmsi INT UNIQUE NOT NULL,
    vessel_name VARCHAR(255),
    vessel_type VARCHAR(100), -- E.g., 'Crude Oil Tanker', 'Bulk Carrier' (From Equasis)
    dwt_tonnage INT,
    built_year INT,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE terminals (
    terminal_id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    owner VARCHAR(255), -- E.g., 'Saudi Aramco', 'Glencore'
    facility_type VARCHAR(100), -- E.g., 'oil', 'coal', 'grain' (From OSM)
    polygon GEOMETRY(Polygon, 4326), -- Terminal boundary geofence
    country_code VARCHAR(3)
);

-- 2. Real-Time Telemetry

CREATE TABLE ais_positions (
    message_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    mmsi INT REFERENCES vessels(mmsi),
    location GEOMETRY(Point, 4326),
    heading FLOAT,
    speed FLOAT,
    nav_status VARCHAR(50),
    timestamp TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Logic & Events Data

CREATE TABLE terminal_events (
    event_id SERIAL PRIMARY KEY,
    mmsi INT REFERENCES vessels(mmsi),
    terminal_id INT REFERENCES terminals(terminal_id),
    event_type VARCHAR(50), -- 'LOAD (DRAUGHT_INCREASE)', 'UNLOAD (DRAUGHT_DECREASE)'
    draught_before FLOAT,
    draught_after FLOAT,
    event_time TIMESTAMP WITH TIME ZONE,
    predicted_commodity VARCHAR(100)
);

CREATE TABLE predicted_trades (
    trade_id SERIAL PRIMARY KEY,
    event_id INT REFERENCES terminal_events(event_id),
    predicted_seller VARCHAR(255),
    seller_probability FLOAT,
    predicted_buyer VARCHAR(255),
    buyer_probability FLOAT,
    commodity VARCHAR(100),
    status VARCHAR(50),
    comtrade_validation_score FLOAT, -- Match score with historical trade flows
    news_mentions JSONB -- Context from Reuters/Nasdaq via RSS
);

-- 4. Global Logistics & Routing (Kubernetes for Commodities)

CREATE TABLE global_suppliers (
    supplier_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    country_iso VARCHAR(3),
    commodities TEXT[], -- e.g. ['crude_oil', 'sugar']
    verification_status VARCHAR(50) DEFAULT 'unverified',
    risk_score FLOAT DEFAULT 50.0,
    contact_email VARCHAR(255),
    notes TEXT
);

CREATE TABLE global_buyers (
    buyer_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    country_iso VARCHAR(3),
    commodities_needed TEXT[],
    verification_status VARCHAR(50) DEFAULT 'unverified',
    risk_score FLOAT DEFAULT 50.0,
    contact_email VARCHAR(255),
    notes TEXT
);

CREATE TABLE rerouting_plans (
    plan_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    mmsi INT REFERENCES vessels(mmsi),
    original_route_id VARCHAR(100),
    alternative_route_id VARCHAR(100),
    risk_level VARCHAR(50),
    strategy TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE verification_logs (
    log_id SERIAL PRIMARY KEY,
    entity_id VARCHAR(50),
    entity_type VARCHAR(20), -- 'supplier' or 'buyer'
    verified_by VARCHAR(100),
    verification_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50),
    findings TEXT
);

-- Indexes for performance (Scalability)
CREATE INDEX idx_terminals_geom ON terminals USING GIST (polygon);
CREATE INDEX idx_ais_positions_geom ON ais_positions USING GIST (location);
CREATE INDEX idx_ais_mmsi_time ON ais_positions(mmsi, timestamp DESC);
