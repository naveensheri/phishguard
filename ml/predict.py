"""Quick CLI check:  python predict.py "http://example-login.xyz/verify" """
import sys
from pathlib import Path

import joblib
from features import url_to_feature_row

if len(sys.argv) < 2:
    sys.exit("Usage: python predict.py <url>")
bundle = joblib.load(Path(__file__).parent / "model.pkl")
model = bundle["model"]
p = float(model.predict_proba([url_to_feature_row(sys.argv[1])])[0][list(model.classes_).index(1)])
print(f"{'PHISHING' if p >= 0.5 else 'LEGITIMATE'} (phishing probability {p:.2f})\n{bundle['disclaimer']}")
