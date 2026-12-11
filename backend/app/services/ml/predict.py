"""
Wrapper the backend uses to consult the ML model. If no model file exists, is_available() is False and the
pipeline transparently uses the rule-based engine only. The bundled model (if any) is trained on a small
SYNTHETIC dataset for demonstration — see the README for plugging in a real dataset.
"""
import logging
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np

from app.core.config import get_settings
from app.services.analyzer.url_features import URLFeatures

logger = logging.getLogger(__name__)

FEATURE_NAMES = [
    "url_length", "domain_length", "dot_count", "subdomain_count", "hyphen_count", "special_char_count",
    "query_param_count", "is_ip_host", "uses_https", "has_at_symbol", "has_suspicious_encoding",
    "subdirectory_count", "is_suspicious_tld", "keyword_count", "has_lookalike_brand",
]


def _model_path() -> Path:
    configured = get_settings().ML_MODEL_PATH
    if configured:
        return Path(configured)
    return Path(__file__).resolve().parents[4] / "ml" / "model.pkl"


@lru_cache
def _load_bundle():
    if not get_settings().ML_ENABLED:
        return None
    path = _model_path()
    if not path.exists():
        logger.warning("ML model not found at %s — running rule-based engine only.", path)
        return None
    try:
        return joblib.load(path)
    except Exception:
        logger.exception("Failed to load ML model from %s", path)
        return None


def is_available() -> bool:
    return _load_bundle() is not None


def features_to_vector(f: URLFeatures) -> np.ndarray:
    return np.array([[
        f.url_length, f.domain_length, f.dot_count, f.subdomain_count, f.hyphen_count, f.special_char_count,
        f.query_param_count, int(f.is_ip_host), int(f.uses_https), int(f.has_at_symbol),
        int(f.has_suspicious_encoding), f.subdirectory_count, int(f.is_suspicious_tld),
        len(f.matched_keywords), int(bool(f.lookalike_brand)),
    ]], dtype=float)


def predict_url(features: URLFeatures) -> dict:
    bundle = _load_bundle()
    if bundle is None:
        return {"available": False, "note": "No trained model file found; using rule-based engine only."}
    try:
        model = bundle["model"]
        proba = model.predict_proba(features_to_vector(features))[0]
        classes = list(model.classes_)
        p = float(proba[classes.index(1)]) if 1 in classes else float(proba.max())
        pred = "PHISHING" if p >= 0.5 else "LEGITIMATE"
        imp = bundle.get("feature_importances")
        top = [FEATURE_NAMES[i] for i in np.argsort(imp)[::-1][:5]] if imp is not None else []
        return {
            "available": True, "prediction": pred, "confidence": round(p if pred == "PHISHING" else 1 - p, 4),
            "score": round(p * 100), "top_features": top,
            "note": bundle.get("disclaimer", "Demo model trained on synthetic data — not validated on real traffic."),
        }
    except Exception:
        logger.exception("ML prediction failed; falling back to rule-based engine only.")
        return {"available": False, "note": "ML prediction failed; using rule-based engine only."}
