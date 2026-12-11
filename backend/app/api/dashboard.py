from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.scan import Scan
from app.schemas.analysis import DashboardStats

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    scans = db.query(Scan).all()
    dist = {"SAFE": 0, "SUSPICIOUS": 0, "DANGEROUS": 0}
    indicators: Counter = Counter()
    by_day: dict[str, int] = defaultdict(int)
    for s in scans:
        dist[s.risk_level] = dist.get(s.risk_level, 0) + 1
        indicators.update(s.indicators or [])
        if s.created_at:
            by_day[s.created_at.strftime("%Y-%m-%d")] += 1
    today = datetime.now(timezone.utc).date()
    activity = []
    for i in range(13, -1, -1):
        key = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        activity.append({"date": key, "scans": by_day.get(key, 0)})
    return DashboardStats(
        total_scans=len(scans), threats_detected=dist["DANGEROUS"] + dist["SUSPICIOUS"],
        safe_count=dist["SAFE"], high_risk_count=dist["DANGEROUS"], risk_distribution=dist,
        scan_activity=activity,
        top_indicators=[{"indicator": k, "count": v} for k, v in indicators.most_common(8)],
    )
