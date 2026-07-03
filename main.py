import os
from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import models
from database import engine, get_db
from dotenv import load_dotenv

load_dotenv()

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Election Management System")

if not os.path.exists("static"):
    os.makedirs("static")

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=FileResponse)
async def read_index():
    if os.path.exists("static/index.html"):
        return FileResponse("static/index.html")
    elif os.path.exists("index.html"):
        return FileResponse("index.html")
    return HTMLResponse("<h1>Election Management System</h1><p>Index page not found.</p>")

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/api/elections")
async def get_elections(db: Session = Depends(get_db)):
    elections = db.query(models.Election).all()
    return elections

@app.get("/api/zones")
async def get_zones(db: Session = Depends(get_db)):
    zones = db.query(models.Zone).all()
    return zones

@app.get("/api/constituencies")
async def get_constituencies(db: Session = Depends(get_db)):
    constituencies = db.query(models.Constituency).all()
    return constituencies

@app.get("/api/candidates")
async def get_candidates(db: Session = Depends(get_db)):
    candidates = db.query(models.Candidate).all()
    return candidates

@app.get("/api/political-parties")
async def get_parties(db: Session = Depends(get_db)):
    parties = db.query(models.PoliticalParty).all()
    return parties

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
