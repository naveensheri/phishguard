"""Training-time features reuse the exact backend extraction code so training and serving never drift."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.services.analyzer.url_features import extract_url_features  # noqa: E402
from app.services.ml.predict import features_to_vector, FEATURE_NAMES  # noqa: E402


def url_to_feature_row(url: str) -> list[float]:
    return features_to_vector(extract_url_features(url))[0].tolist()


__all__ = ["url_to_feature_row", "FEATURE_NAMES", "extract_url_features"]
