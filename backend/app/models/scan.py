import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Integer, DateTime, Text, JSON
from app.core.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class Scan(Base):
    """One analysis record. Raw message bodies are stored only if explicitly enabled AND requested."""
    __tablename__ = "scans"

    id = Column(String, primary_key=True, default=_uuid)
    input_type = Column(String, nullable=False)
    target = Column(String, nullable=False)
    raw_content = Column(Text, nullable=True)
    risk_score = Column(Integer, nullable=False)
    risk_level = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    rule_based_score = Column(Integer, nullable=True)
    ml_score = Column(Integer, nullable=True)
    ml_prediction = Column(String, nullable=True)
    ml_confidence = Column(Float, nullable=True)
    reasons = Column(JSON, nullable=True)
    indicators = Column(JSON, nullable=True)
    recommended_action = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
