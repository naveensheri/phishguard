"""Pipeline: input -> features -> rule engine -> ML (optional) -> aggregation -> explainable result."""
from dataclasses import dataclass
from app.services.analyzer.url_features import extract_url_features
from app.services.analyzer.message_features import extract_message_features
from app.services.analyzer.scoring import score_url, score_message, classify_risk_level, recommended_action, Factor
from app.services.ml import predict as ml_predict


@dataclass
class EngineResult:
    target: str
    rule_based_score: int
    factors: list[Factor]
    ml: dict
    final_score: int
    risk_level: str
    confidence: float
    indicators: list[str]
    recommended_action: str


def _combine(rule: int, ml: dict) -> tuple[int, float]:
    if not ml.get("available"):
        return rule, round(min(0.55 + rule / 200, 0.9), 2)
    final = max(0, min(round(0.6 * rule + 0.4 * ml["score"]), 100))
    agreement = 1 - abs(rule - ml["score"]) / 100
    return final, min(round(0.6 + 0.35 * agreement, 2), 0.99)


def _build(target, rule, factors, ml, input_type) -> EngineResult:
    final, conf = _combine(rule, ml)
    level = classify_risk_level(final)
    return EngineResult(target, rule, factors, ml, final, level, conf, [f.label for f in factors],
                        recommended_action(level, input_type))


def analyze_url(raw_url: str) -> EngineResult:
    feats = extract_url_features(raw_url)
    rule, factors = score_url(feats)
    ml = ml_predict.predict_url(feats) if ml_predict.is_available() else {"available": False}
    return _build(feats.host or raw_url, rule, factors, ml, "url")


def analyze_message(message: str, sender: str | None = None) -> EngineResult:
    feats = extract_message_features(message, sender)
    rule, factors = score_message(feats)
    ml = {"available": False, "note": "ML scoring for raw messages is not trained; using the rule-based engine only."}
    target = feats.sender_domain or (feats.urls_found[0] if feats.urls_found else "[message]")
    return _build(target, rule, factors, ml, "message")
