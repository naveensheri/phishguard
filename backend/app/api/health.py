from fastapi import APIRouter
from app.services.ml import predict as ml_predict

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "PhishGuard API", "ml_model_loaded": ml_predict.is_available()}
