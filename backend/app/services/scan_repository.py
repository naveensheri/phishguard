from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.models.scan import Scan
from app.services.analyzer.engine import EngineResult


def save_scan(db: Session, input_type: str, r: EngineResult, raw_message: str | None = None, store_raw: bool = False) -> Scan:
    keep_raw = store_raw and get_settings().STORE_RAW_MESSAGE_CONTENT
    scan = Scan(
        input_type=input_type, target=r.target, raw_content=raw_message if keep_raw else None,
        risk_score=r.final_score, risk_level=r.risk_level, confidence=r.confidence,
        rule_based_score=r.rule_based_score, ml_score=r.ml.get("score"), ml_prediction=r.ml.get("prediction"),
        ml_confidence=r.ml.get("confidence"), reasons=[f.__dict__ for f in r.factors],
        indicators=r.indicators, recommended_action=r.recommended_action,
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return scan
