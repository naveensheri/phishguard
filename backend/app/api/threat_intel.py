from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.analysis import ThreatIntelResponse
from app.services.threat_intelligence.service import fetch_threat_intelligence

router = APIRouter(prefix="/api/threat-intelligence", tags=["threat-intelligence"])


@router.get("", response_model=ThreatIntelResponse)
def get_threat_intelligence(db: Session = Depends(get_db)):
    return ThreatIntelResponse(**fetch_threat_intelligence(db))
