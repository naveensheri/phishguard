from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.scan import Scan
from app.schemas.analysis import ScanSummary, ScanDetail

router = APIRouter(prefix="/api/scans", tags=["scans"])


@router.get("", response_model=list[ScanSummary])
def list_scans(
    db: Session = Depends(get_db),
    q: Optional[str] = Query(default=None, max_length=200),
    risk_level: Optional[str] = Query(default=None, pattern="^(SAFE|SUSPICIOUS|DANGEROUS)$"),
    input_type: Optional[str] = Query(default=None, pattern="^(url|message|domain)$"),
    days: Optional[int] = Query(default=None, ge=1, le=365),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    query = db.query(Scan)
    if q:
        query = query.filter(Scan.target.ilike(f"%{q.strip()}%"))
    if risk_level:
        query = query.filter(Scan.risk_level == risk_level)
    if input_type:
        query = query.filter(Scan.input_type == input_type)
    if days:
        query = query.filter(Scan.created_at >= datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=days))
    return query.order_by(Scan.created_at.desc()).offset(offset).limit(limit).all()


@router.get("/{scan_id}", response_model=ScanDetail)
def get_scan(scan_id: str, db: Session = Depends(get_db)):
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return scan
