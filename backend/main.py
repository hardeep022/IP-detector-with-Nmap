import sys
from pathlib import Path

# Ensure backend directory is in sys.path for direct python execution
_backend_dir = str(Path(__file__).resolve().parent)
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database.session import Base, engine, SessionLocal, migrate_db_schema
from app.api.router import api_router
from app.services.seed_data import seed_lab_environment

# Auto-Create DB Tables on first startup & auto-migrate missing columns
Base.metadata.create_all(bind=engine)
migrate_db_schema(engine)

app = FastAPI(
    title="RedOps AI",
    version="2.0.0",
    description="RedOps AI — AI-Assisted Penetration Testing & Attack-Surface Analysis Platform. Developed by Hardeep Singh (2026)."
)

# CORS Policy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers under both /api and /api/v1
app.include_router(api_router, prefix="/api")
app.include_router(api_router, prefix="/api/v1")

@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    try:
        seed_lab_environment(db)
    finally:
        db.close()

@app.get("/")
def root():
    return {
        "status": "online",
        "app": "RedOps AI",
        "title": "AI-Assisted Penetration Testing & Attack-Surface Analysis Platform",
        "developer": "Hardeep Singh",
        "year": 2026,
        "docs": "/docs",
        "lab_mode": True
    }
