-- Sample Seed Data for Election Management System

-- 1. Zones
INSERT INTO zone (zone_name, zone_type) VALUES ('Northern State', 'STATE');
INSERT INTO zone (zone_name, zone_type, parent_zone_id) VALUES ('Central District', 'DISTRICT', 1);

-- 2. Constituencies
INSERT INTO constituency (constituency_name, constituency_type, zone_id) VALUES ('Main City North', 'PARLIAMENTARY', 2);
INSERT INTO constituency (constituency_name, constituency_type, zone_id) VALUES ('Main City South', 'PARLIAMENTARY', 2);

-- 3. Polling Stations
INSERT INTO polling_station (station_name, street, city, state, postal_code, constituency_id) 
VALUES ('Government High School', '123 School St', 'Main City', 'Northern State', '110001', 1);

-- 4. Political Parties
INSERT INTO political_party (party_name, party_abbreviation, symbol_url) 
VALUES ('Democratic Progress Party', 'DPP', 'https://example.com/dpp_symbol.png');
INSERT INTO political_party (party_name, party_abbreviation, symbol_url) 
VALUES ('Unity Coalition', 'UC', 'https://example.com/uc_symbol.png');

-- 5. Applications
INSERT INTO application (application_type, status) VALUES ('VOTER_REG', 'APPROVED');
INSERT INTO application (application_type, status) VALUES ('CANDIDATE_NOM', 'APPROVED');

-- 6. People (Base for Voters, Staff, Candidates)
INSERT INTO person (national_id, first_name, last_name, date_of_birth, gender, constituency_id, application_id)
VALUES ('ID12345', 'John', 'Doe', '1990-05-15', 'MALE', 1, 1);

INSERT INTO person (national_id, first_name, last_name, date_of_birth, gender, constituency_id, application_id)
VALUES ('ID67890', 'Jane', 'Smith', '1985-11-20', 'FEMALE', 1, 2);

-- 7. Candidates
INSERT INTO candidate (person_id, party_id, education) VALUES (2, 1, 'PhD in Political Science');

-- 8. Elections
INSERT INTO election (election_name, election_type, election_date, nomination_deadline, status) 
VALUES ('General Election 2026', 'GENERAL', '2026-11-05', '2026-10-01 23:59:59', 'UPCOMING');

-- 9. Staff
INSERT INTO staff (person_id, role, station_id, election_id) VALUES (1, 'PRESIDING_OFFICER', 1, 1);

-- 10. Nominations
INSERT INTO nomination (candidate_id, election_id, constituency_id, application_id, status) 
VALUES (2, 1, 1, 2, 'APPROVED');
