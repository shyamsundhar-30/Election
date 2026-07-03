from sqlalchemy.orm import Session
from database import engine, SessionLocal
import models
import datetime

def seed():
    db = SessionLocal()
    # 1. Zones
    z1 = models.Zone(zone_name="Northern State", zone_type="STATE")
    db.add(z1)
    db.commit()
    db.refresh(z1)
    
    z2 = models.Zone(zone_name="Central District", zone_type="DISTRICT", parent_zone_id=z1.zone_id)
    db.add(z2)
    db.commit()
    db.refresh(z2)
    
    # 2. Constituencies
    c1 = models.Constituency(constituency_name="Main City North", constituency_type="PARLIAMENTARY", zone_id=z2.zone_id)
    c2 = models.Constituency(constituency_name="Main City South", constituency_type="PARLIAMENTARY", zone_id=z2.zone_id)
    db.add_all([c1, c2])
    db.commit()
    
    # 3. Political Parties
    p1 = models.PoliticalParty(party_name="Democratic Progress Party", party_abbreviation="DPP")
    p2 = models.PoliticalParty(party_name="Unity Coalition", party_abbreviation="UC")
    db.add_all([p1, p2])
    db.commit()
    
    # 4. Elections
    e1 = models.Election(
        election_name="General Election 2026", 
        election_type="GENERAL", 
        election_date=datetime.date(2026, 11, 5),
        status="UPCOMING"
    )
    db.add(e1)
    db.commit()
    
    print("Database seeded successfully!")
    db.close()

if __name__ == "__main__":
    seed()
