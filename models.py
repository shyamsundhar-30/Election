import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Date, Text, TIMESTAMP, Boolean
from sqlalchemy.orm import relationship
from database import Base

class Zone(Base):
    __tablename__ = "zone"
    zone_id = Column(Integer, primary_key=True, index=True)
    zone_name = Column(String(100), nullable=False)
    zone_type = Column(String(50), nullable=False)
    parent_zone_id = Column(Integer, ForeignKey("zone.zone_id"), nullable=True)
    
    parent = relationship("Zone", remote_side=[zone_id])
    constituencies = relationship("Constituency", back_populates="zone")

class Constituency(Base):
    __tablename__ = "constituency"
    constituency_id = Column(Integer, primary_key=True, index=True)
    constituency_name = Column(String(100), nullable=False)
    constituency_type = Column(String(50), nullable=False)
    zone_id = Column(Integer, ForeignKey("zone.zone_id", ondelete="CASCADE"))
    
    zone = relationship("Zone", back_populates="constituencies")
    polling_stations = relationship("PollingStation", back_populates="constituency")
    persons = relationship("Person", back_populates="constituency")

class PollingStation(Base):
    __tablename__ = "polling_station"
    station_id = Column(Integer, primary_key=True, index=True)
    station_name = Column(String(150), nullable=False)
    street = Column(String(255))
    city = Column(String(100))
    state = Column(String(100))
    postal_code = Column(String(20))
    constituency_id = Column(Integer, ForeignKey("constituency.constituency_id", ondelete="CASCADE"))
    status = Column(String(20), default="ACTIVE")
    
    constituency = relationship("Constituency", back_populates="polling_stations")
    wards = relationship("Ward", back_populates="station")

class Ward(Base):
    __tablename__ = "ward"
    station_id = Column(Integer, ForeignKey("polling_station.station_id", ondelete="CASCADE"), primary_key=True)
    ward_id = Column(String(50), primary_key=True)
    ward_head = Column(String(100))
    total_people = Column(Integer, default=0)
    
    station = relationship("PollingStation", back_populates="wards")

class Application(Base):
    __tablename__ = "application"
    application_id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("person.person_id", ondelete="CASCADE"))
    application_type = Column(String(50), nullable=False)
    submission_date = Column(TIMESTAMP(timezone=True), default=datetime.datetime.now)
    status = Column(String(20), default="PENDING")
    processed_by = Column(Integer)
    rejection_reason = Column(Text)
    
    person = relationship("Person", back_populates="applications", foreign_keys=[person_id])

class Person(Base):
    __tablename__ = "person"
    person_id = Column(Integer, primary_key=True, index=True)
    national_id = Column(String(50), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    gender = Column(String(10))
    street = Column(String(255))
    city = Column(String(100))
    state = Column(String(100))
    pincode = Column(String(20))
    constituency_id = Column(Integer, ForeignKey("constituency.constituency_id", ondelete="SET NULL"), index=True)
    application_id = Column(Integer, ForeignKey("application.application_id", ondelete="SET NULL"))
    
    constituency = relationship("Constituency", back_populates="persons")
    applications = relationship("Application", back_populates="person", foreign_keys=[Application.person_id])
    phones = relationship("PersonPhone", back_populates="person")
    emails = relationship("PersonEmail", back_populates="person")
    candidate = relationship("Candidate", uselist=False, back_populates="person")

class PersonPhone(Base):
    __tablename__ = "person_phone"
    person_id = Column(Integer, ForeignKey("person.person_id", ondelete="CASCADE"), primary_key=True)
    phone_number = Column(String(20), primary_key=True)
    
    person = relationship("Person", back_populates="phones")

class PersonEmail(Base):
    __tablename__ = "person_email"
    person_id = Column(Integer, ForeignKey("person.person_id", ondelete="CASCADE"), primary_key=True)
    email = Column(String(255), primary_key=True)
    
    person = relationship("Person", back_populates="emails")

class PoliticalParty(Base):
    __tablename__ = "political_party"
    party_id = Column(Integer, primary_key=True, index=True)
    party_name = Column(String(150), unique=True, nullable=False)
    party_abbreviation = Column(String(20))
    symbol_url = Column(Text)
    founded_date = Column(Date)
    registration_status = Column(String(20), default="ACTIVE")
    
    candidates = relationship("Candidate", back_populates="party")

class Candidate(Base):
    __tablename__ = "candidate"
    person_id = Column(Integer, ForeignKey("person.person_id", ondelete="CASCADE"), primary_key=True)
    party_id = Column(Integer, ForeignKey("political_party.party_id", ondelete="SET NULL"))
    education = Column(Text)
    
    person = relationship("Person", back_populates="candidate")
    party = relationship("PoliticalParty", back_populates="candidates")

class Election(Base):
    __tablename__ = "election"
    election_id = Column(Integer, primary_key=True, index=True)
    election_name = Column(String(150), nullable=False)
    election_type = Column(String(50), nullable=False)
    election_date = Column(Date, nullable=False)
    nomination_start_date = Column(TIMESTAMP(timezone=True))
    nomination_deadline = Column(TIMESTAMP(timezone=True))
    status = Column(String(20), default="UPCOMING")
    
    nominations = relationship("Nomination", back_populates="election")
    vote_counts = relationship("VoteCount", back_populates="election")

class Nomination(Base):
    __tablename__ = "nomination"
    nomination_id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidate.person_id", ondelete="CASCADE"))
    election_id = Column(Integer, ForeignKey("election.election_id", ondelete="CASCADE"), index=True)
    constituency_id = Column(Integer, ForeignKey("constituency.constituency_id", ondelete="CASCADE"))
    application_id = Column(Integer, ForeignKey("application.application_id", ondelete="CASCADE"))
    submission_date = Column(TIMESTAMP(timezone=True), default=datetime.datetime.now)
    reviewed_by = Column(Integer, ForeignKey("staff.staff_id", ondelete="SET NULL"))
    status = Column(String(20), default="PENDING")
    rejection_reason = Column(Text)
    
    election = relationship("Election", back_populates="nominations")

class Staff(Base):
    __tablename__ = "staff"
    staff_id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("person.person_id", ondelete="CASCADE"))
    role = Column(String(50), nullable=False)
    station_id = Column(Integer, ForeignKey("polling_station.station_id", ondelete="SET NULL"))
    election_id = Column(Integer, ForeignKey("election.election_id", ondelete="CASCADE"))

class VoteCount(Base):
    __tablename__ = "vote_count"
    candidate_id = Column(Integer, ForeignKey("candidate.person_id", ondelete="CASCADE"), primary_key=True)
    election_id = Column(Integer, ForeignKey("election.election_id", ondelete="CASCADE"), primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("polling_station.station_id", ondelete="CASCADE"), primary_key=True)
    total_votes = Column(Integer, default=0)
    count_status = Column(String(20), default="PENDING")
    counted_at = Column(TIMESTAMP(timezone=True), default=datetime.datetime.now)
    
    election = relationship("Election", back_populates="vote_counts")

class PartyAlliance(Base):
    __tablename__ = "party_alliance"
    party_id = Column(Integer, ForeignKey("political_party.party_id", ondelete="CASCADE"), primary_key=True)
    allied_party_id = Column(Integer, ForeignKey("political_party.party_id", ondelete="CASCADE"), primary_key=True)
    alliance_name = Column(String(100))

class Observer(Base):
    __tablename__ = "observer"
    observer_id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("person.person_id", ondelete="CASCADE"))
    organization_name = Column(String(150))
    accreditation_number = Column(String(50), unique=True)
    accreditation_status = Column(String(20), default="PENDING")
    election_id = Column(Integer, ForeignKey("election.election_id", ondelete="CASCADE"))
    assigned_station_id = Column(Integer, ForeignKey("polling_station.station_id", ondelete="SET NULL"))

class Ballot(Base):
    __tablename__ = "ballot"
    ballot_id = Column(Integer, primary_key=True, index=True)
    election_id = Column(Integer, ForeignKey("election.election_id", ondelete="CASCADE"))
    station_id = Column(Integer, ForeignKey("polling_station.station_id", ondelete="CASCADE"))
    serial_number = Column(String(50), unique=True, nullable=False)
    status = Column(String(20), default="UNUSED")

class VotingRecord(Base):
    __tablename__ = "voting_record"
    voter_id = Column(Integer, ForeignKey("person.person_id", ondelete="CASCADE"), primary_key=True)
    election_id = Column(Integer, ForeignKey("election.election_id", ondelete="CASCADE"), primary_key=True)
    station_id = Column(Integer, ForeignKey("polling_station.station_id", ondelete="SET NULL"))
    ballot_id = Column(Integer, ForeignKey("ballot.ballot_id", ondelete="SET NULL"))
    voting_timestamp = Column(TIMESTAMP(timezone=True), default=datetime.datetime.now)

class ElectionResult(Base):
    __tablename__ = "election_result"
    election_id = Column(Integer, ForeignKey("election.election_id", ondelete="CASCADE"), primary_key=True)
    constituency_id = Column(Integer, ForeignKey("constituency.constituency_id", ondelete="CASCADE"), primary_key=True)
    winner_candidate_id = Column(Integer, ForeignKey("candidate.person_id", ondelete="SET NULL"))
    total_votes_cast = Column(Integer, default=0)
    total_valid_votes = Column(Integer, default=0)
    total_spoiled_votes = Column(Integer, default=0)
    declared_at = Column(TIMESTAMP(timezone=True))
    result_status = Column(String(20), default="PROVISIONAL")

class Complaint(Base):
    __tablename__ = "complaint"
    complaint_id = Column(Integer, primary_key=True, index=True)
    filed_by_person_id = Column(Integer, ForeignKey("person.person_id", ondelete="CASCADE"))
    election_id = Column(Integer, ForeignKey("election.election_id", ondelete="CASCADE"))
    constituency_id = Column(Integer, ForeignKey("constituency.constituency_id", ondelete="SET NULL"))
    complaint_type = Column(String(50))
    description = Column(Text, nullable=False)
    filed_at = Column(TIMESTAMP(timezone=True), default=datetime.datetime.now)
    status = Column(String(20), default="OPEN")
    resolved_by = Column(Integer, ForeignKey("staff.staff_id", ondelete="SET NULL"))
    resolution = Column(Text)

class AuditReport(Base):
    __tablename__ = "audit_report"
    report_id = Column(Integer, primary_key=True, index=True)
    election_id = Column(Integer, ForeignKey("election.election_id", ondelete="CASCADE"))
    generated_by = Column(Integer, ForeignKey("staff.staff_id", ondelete="SET NULL"))
    generated_at = Column(TIMESTAMP(timezone=True), default=datetime.datetime.now)
    report_type = Column(String(50))
    report_content = Column(Text)
    status = Column(String(20), default="DRAFT")
