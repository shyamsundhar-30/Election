
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE zone (
    zone_id SERIAL PRIMARY KEY,
    zone_name VARCHAR(100) NOT NULL,
    zone_type VARCHAR(50) NOT NULL, 
    parent_zone_id INTEGER REFERENCES zone(zone_id) ON DELETE SET NULL
);

-- Constituency table
CREATE TABLE constituency (
    constituency_id SERIAL PRIMARY KEY,
    constituency_name VARCHAR(100) NOT NULL,
    constituency_type VARCHAR(50) NOT NULL, 
    zone_id INTEGER REFERENCES zone(zone_id) ON DELETE CASCADE
);

-- Polling Station table
CREATE TABLE polling_station (
    station_id SERIAL PRIMARY KEY,
    station_name VARCHAR(150) NOT NULL,
    street VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    postal_code VARCHAR(20),
    constituency_id INTEGER REFERENCES constituency(constituency_id) ON DELETE CASCADE,
    status VARCHAR(20) DEFAULT 'ACTIVE'
);

-- Ward table
CREATE TABLE ward (
    station_id INTEGER REFERENCES polling_station(station_id) ON DELETE CASCADE,
    ward_id VARCHAR(50),
    ward_head VARCHAR(100),
    total_people INTEGER DEFAULT 0,
    PRIMARY KEY (station_id, ward_id)
);

-----------------------------------------------------------
-- 2. People & Applications
-----------------------------------------------------------

-- Application table (Internal tracker for registrations/changes)
CREATE TABLE application (
    application_id SERIAL PRIMARY KEY,
    person_id INTEGER, 
    application_type VARCHAR(50) NOT NULL,
    submission_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'PENDING', 
    processed_by INTEGER,
    rejection_reason TEXT
);

-- Person (Voter) table - Base for all participants
CREATE TABLE person (
    person_id SERIAL PRIMARY KEY,
    national_id VARCHAR(50) UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(10),
    street VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    pincode VARCHAR(20),
    constituency_id INTEGER REFERENCES constituency(constituency_id) ON DELETE SET NULL,
    application_id INTEGER REFERENCES application(application_id) ON DELETE SET NULL
);

-- Add person_id FK back to application table now that person exists
ALTER TABLE application ADD CONSTRAINT fk_application_person FOREIGN KEY (person_id) REFERENCES person(person_id) ON DELETE CASCADE;

-- Contact Phone
CREATE TABLE person_phone (
    person_id INTEGER REFERENCES person(person_id) ON DELETE CASCADE,
    phone_number VARCHAR(20) NOT NULL,
    PRIMARY KEY (person_id, phone_number)
);

-- Contact Email
CREATE TABLE person_email (
    person_id INTEGER REFERENCES person(person_id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL,
    PRIMARY KEY (person_id, email)
);

-----------------------------------------------------------
-- 3. Political Parties & Candidates
-----------------------------------------------------------

-- Political Party
CREATE TABLE political_party (
    party_id SERIAL PRIMARY KEY,
    party_name VARCHAR(150) UNIQUE NOT NULL,
    party_abbreviation VARCHAR(20),
    symbol_url TEXT,
    founded_date DATE,
    registration_status VARCHAR(20) DEFAULT 'ACTIVE'
);

-- Party Alliance (e.g., Coalitions)
CREATE TABLE party_alliance (
    party_id INTEGER REFERENCES political_party(party_id) ON DELETE CASCADE,
    allied_party_id INTEGER REFERENCES political_party(party_id) ON DELETE CASCADE,
    alliance_name VARCHAR(100),
    PRIMARY KEY (party_id, allied_party_id)
);

-- Candidate table
CREATE TABLE candidate (
    person_id INTEGER PRIMARY KEY REFERENCES person(person_id) ON DELETE CASCADE,
    party_id INTEGER REFERENCES political_party(party_id) ON DELETE SET NULL,
    education TEXT
);

-----------------------------------------------------------
-- 4. Election Management
-----------------------------------------------------------

-- Election Entity
CREATE TABLE election (
    election_id SERIAL PRIMARY KEY,
    election_name VARCHAR(150) NOT NULL,
    election_type VARCHAR(50) NOT NULL, 
    election_date DATE NOT NULL,
    nomination_start_date TIMESTAMP WITH TIME ZONE,
    nomination_deadline TIMESTAMP WITH TIME ZONE,
    status VARCHAR(20) DEFAULT 'UPCOMING' 
);

-- Station Staff
CREATE TABLE staff (
    staff_id SERIAL PRIMARY KEY,
    person_id INTEGER REFERENCES person(person_id) ON DELETE CASCADE,
    role VARCHAR(50) NOT NULL,
    station_id INTEGER REFERENCES polling_station(station_id) ON DELETE SET NULL,
    election_id INTEGER REFERENCES election(election_id) ON DELETE CASCADE
);

-- Nomination Entry
CREATE TABLE nomination (
    nomination_id SERIAL PRIMARY KEY,
    candidate_id INTEGER REFERENCES candidate(person_id) ON DELETE CASCADE,
    election_id INTEGER REFERENCES election(election_id) ON DELETE CASCADE,
    constituency_id INTEGER REFERENCES constituency(constituency_id) ON DELETE CASCADE,
    application_id INTEGER REFERENCES application(application_id) ON DELETE CASCADE,
    submission_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    reviewed_by INTEGER REFERENCES staff(staff_id) ON DELETE SET NULL,
    status VARCHAR(20) DEFAULT 'PENDING',
    rejection_reason TEXT
);

-- Observers
CREATE TABLE observer (
    observer_id SERIAL PRIMARY KEY,
    person_id INTEGER REFERENCES person(person_id) ON DELETE CASCADE,
    organization_name VARCHAR(150),
    accreditation_number VARCHAR(50) UNIQUE,
    accreditation_status VARCHAR(20) DEFAULT 'PENDING',
    election_id INTEGER REFERENCES election(election_id) ON DELETE CASCADE,
    assigned_station_id INTEGER REFERENCES polling_station(station_id) ON DELETE SET NULL
);

-----------------------------------------------------------
-- 5. Voting & Results
-----------------------------------------------------------

-- Ballots at Polling Stations
CREATE TABLE ballot (
    ballot_id SERIAL PRIMARY KEY,
    election_id INTEGER REFERENCES election(election_id) ON DELETE CASCADE,
    station_id INTEGER REFERENCES polling_station(station_id) ON DELETE CASCADE,
    serial_number VARCHAR(50) UNIQUE NOT NULL,
    status VARCHAR(20) DEFAULT 'UNUSED' 
);

-- Voting Record (Tracks who has voted, but not for whom - for privacy)
CREATE TABLE voting_record (
    voter_id INTEGER REFERENCES person(person_id) ON DELETE CASCADE,
    election_id INTEGER REFERENCES election(election_id) ON DELETE CASCADE,
    station_id INTEGER REFERENCES polling_station(station_id) ON DELETE SET NULL,
    ballot_id INTEGER REFERENCES ballot(ballot_id) ON DELETE SET NULL,
    voting_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (voter_id, election_id)
);

-- Vote Count (Aggregated counts per station)
CREATE TABLE vote_count (
    candidate_id INTEGER REFERENCES candidate(person_id) ON DELETE CASCADE,
    election_id INTEGER REFERENCES election(election_id) ON DELETE CASCADE,
    station_id INTEGER REFERENCES polling_station(station_id) ON DELETE CASCADE,
    total_votes INTEGER DEFAULT 0,
    count_status VARCHAR(20) DEFAULT 'PENDING',
    counted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (candidate_id, election_id, station_id)
);

-- Election result declared
CREATE TABLE election_result (
    election_id INTEGER REFERENCES election(election_id) ON DELETE CASCADE,
    constituency_id INTEGER REFERENCES constituency(constituency_id) ON DELETE CASCADE,
    winner_candidate_id INTEGER REFERENCES candidate(person_id) ON DELETE SET NULL,
    total_votes_cast INTEGER DEFAULT 0,
    total_valid_votes INTEGER DEFAULT 0,
    total_spoiled_votes INTEGER DEFAULT 0,
    declared_at TIMESTAMP WITH TIME ZONE,
    result_status VARCHAR(20) DEFAULT 'PROVISIONAL', 
    PRIMARY KEY (election_id, constituency_id)
);

-----------------------------------------------------------
-- 6. Feedback & Auditing
-----------------------------------------------------------

-- Complaints
CREATE TABLE complaint (
    complaint_id SERIAL PRIMARY KEY,
    filed_by_person_id INTEGER REFERENCES person(person_id) ON DELETE CASCADE,
    election_id INTEGER REFERENCES election(election_id) ON DELETE CASCADE,
    constituency_id INTEGER REFERENCES constituency(constituency_id) ON DELETE SET NULL,
    complaint_type VARCHAR(50),
    description TEXT NOT NULL,
    filed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'OPEN',
    resolved_by INTEGER REFERENCES staff(staff_id) ON DELETE SET NULL,
    resolution TEXT
);

-- Audit Reports
CREATE TABLE audit_report (
    report_id SERIAL PRIMARY KEY,
    election_id INTEGER REFERENCES election(election_id) ON DELETE CASCADE,
    generated_by INTEGER REFERENCES staff(staff_id) ON DELETE SET NULL,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    report_type VARCHAR(50),
    report_content TEXT,
    status VARCHAR(20) DEFAULT 'DRAFT'
);

-----------------------------------------------------------
-- 7. Indexes for common lookups
-----------------------------------------------------------
CREATE INDEX idx_person_national_id ON person(national_id);
CREATE INDEX idx_voter_constituency ON person(constituency_id);
CREATE INDEX idx_nomination_election ON nomination(election_id);
CREATE INDEX idx_voting_record_voter ON voting_record(voter_id);
CREATE INDEX idx_vote_count_election ON vote_count(election_id);
