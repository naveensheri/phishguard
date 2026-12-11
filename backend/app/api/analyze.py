import logging
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.schemas.analysis import URLAnalyzeRequest, MessageAnalyzeRequest, AnalysisResult, MLResult, DetectionFactor
from app.services.analyzer import engine
from app.services.scan_repository import save_scan

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/analyze", tags=["analyze"])


def _to_result(input_type: str, scan, r) -> AnalysisResult:
    return AnalysisResult(
        scan_id=scan.id, input_type=input_type, target=r.target, risk_score=r.final_score,
        risk_level=r.risk_level, confidence=r.confidence, rule_based_score=r.rule_based_score,
        ml=MLResult(**{k: r.ml.get(k) for k in ("available", "prediction", "confidence", "score", "note")},
                    top_features=r.ml.get("top_features", [])),
        reasons=[DetectionFactor(label=f.label, detail=f.detail, weight=f.weight, severity=f.severity) for f in r.factors],
        indicators=r.indicators, recommended_action=r.recommended_action, timestamp=scan.created_at,
    )


@router.post("/url", response_model=AnalysisResult)
@limiter.limit("30/minute")
def analyze_url(request: Request, payload: URLAnalyzeRequest, db: Session = Depends(get_db)):
    try:
        result = engine.analyze_url(payload.url)
    except Exception:
        logger.exception("URL analysis failed")
        raise HTTPException(status_code=422, detail="Unable to analyze this URL. Please check the format.")
    return _to_result("url", save_scan(db, "url", result), result)


@router.post("/message", response_model=AnalysisResult)
@limiter.limit("30/minute")
def analyze_message(request: Request, payload: MessageAnalyzeRequest, db: Session = Depends(get_db)):
    try:
        result = engine.analyze_message(payload.message, payload.sender)
    except Exception:
        logger.exception("Message analysis failed")
        raise HTTPException(status_code=422, detail="Unable to analyze this message.")
    scan = save_scan(db, "message", result, raw_message=payload.message, store_raw=payload.store_raw_content)
    return _to_result("message", scan, result)
