"""
Train the PhishGuard URL classifier.

    python train.py                       # synthetic DEMO dataset (not a validated detector)
    python train.py --dataset real.csv    # real dataset, columns: url,label

The synthetic dataset is trivially separable, so its near-perfect score says nothing about real-world accuracy.
"""
import argparse
import csv
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from features import url_to_feature_row, FEATURE_NAMES
from dataset.synthetic_generator import generate, write_csv

HERE = Path(__file__).parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset")
    ap.add_argument("--model", default="random_forest", choices=["random_forest", "logistic_regression"])
    ap.add_argument("--out", default=str(HERE / "model.pkl"))
    args = ap.parse_args()

    synthetic = args.dataset is None
    path = HERE / "dataset" / "synthetic_urls.csv" if synthetic else Path(args.dataset)
    if synthetic:
        write_csv(path, generate())
        print("[!] Training on the SYNTHETIC demo dataset. Supply --dataset with real data for a credible model.")

    with path.open() as f:
        rows = list(csv.DictReader(f))
    X = np.array([url_to_feature_row(r["url"]) for r in rows])
    y = np.array([int(r["label"]) for r in rows])
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    model = (RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42, class_weight="balanced")
             if args.model == "random_forest" else LogisticRegression(max_iter=1000, class_weight="balanced"))
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    print(f"Held-out accuracy: {accuracy_score(yte, pred):.3f}")
    print(classification_report(yte, pred, target_names=["legitimate", "phishing"], zero_division=0))

    imp = getattr(model, "feature_importances_", None)
    if imp is None:
        imp = np.abs(model.coef_[0])
    disclaimer = ("Demo model trained on a SYNTHETIC dataset. Not validated against real-world phishing traffic."
                  if synthetic else f"Trained on {path.name}. Validate before production use.")
    joblib.dump({"model": model, "feature_names": FEATURE_NAMES, "feature_importances": imp,
                 "disclaimer": disclaimer}, args.out)
    print(f"Saved model to {args.out}")


if __name__ == "__main__":
    main()
