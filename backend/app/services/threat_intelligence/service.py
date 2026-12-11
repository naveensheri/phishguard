"""
Threat intelligence. Local-first; an external feed is optional, configured only via environment variables,
and the app keeps working with local data if it is disabled or unavailable.
"""
import logging
from collections import Counter
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.scan import Scan

logger = logging.getLogger(__name__)

# Obviously fake / reserved domains used only to populate the demo list. Never real sites.
DEMO_KNOWN_MALICIOUS = [
    "secure-login-verify.example", "account-update.invalid", "paypal-security-check.example",
    "192.0.2.55",  # TEST-NET-1 (RFC 5737)
]


def _local(db: Session) -> dict:
    scans = db.query(Scan).all()
    counter: Counter = Counter()
    dist = {"SAFE": 0, "SUSPICIOUS": 0, "DANGEROUS": 0}
    for s in scans:
        dist[s.risk_level] = dist.get(s.risk_level, 0) + 1
        counter.update(s.indicators or [])
    recent = (db.query(Scan).filter(Scan.risk_level == "DANGEROUS")
              .order_by(Scan.created_at.desc()).limit(10).all())
    return {"recent_threats": recent, "risk_distribution": dist,
            "common_indicators": [{"indicator": k, "count": v} for k, v in counter.most_common(10)]}


def fetch_threat_intelligence(db: Session) -> dict:
    settings = get_settings()
    local = _local(db)
    note = "External threat intelligence is not configured. Showing locally derived data only."
    if settings.THREAT_INTEL_ENABLED and settings.THREAT_INTEL_API_KEY:
        try:
            # Hook for a real provider (use httpx with a short timeout and the key from settings).
            raise NotImplementedError("No external provider implemented in this build.")
        except Exception:
            logger.warning("External threat intelligence unavailable; using local data.")
            note = "Unable to retrieve external threat intelligence. Local analysis is still available."
    return {"source": "local", "known_malicious_domains": DEMO_KNOWN_MALICIOUS, "note": note, **local}
