"""
train_model.py
---------------
Ye script transactions.csv se XGBoost model train karta hai jo predict karta
hai ki koi transaction FRAUD hai ya GENUINE.
"""

import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    classification_report, roc_auc_score, precision_score, recall_score
)
import joblib
import os
import json

BASE_DIR = os.path.dirname(__file__)
DATA_PATH = os.path.join(BASE_DIR, "data", "transactions.csv")
ARTIFACT_DIR = os.path.join(BASE_DIR, "artifacts")
os.makedirs(ARTIFACT_DIR, exist_ok=True)

CATEGORICAL_COLS = ["merchant_category", "country", "payment_type"]
FEATURE_COLS = [
    "amount", "merchant_category", "country", "payment_type", "txn_hour",
    "is_new_device", "time_since_last_txn_min", "txn_count_last_1hr",
    "distance_from_home_km",
]


def main():
    print("📥 Loading dataset...")
    df = pd.read_csv(DATA_PATH)

    # --- Feature Engineering: categorical encoding ---
    encoders = {}
    df_enc = df.copy()
    for col in CATEGORICAL_COLS:
        le = LabelEncoder()
        df_enc[col] = le.fit_transform(df_enc[col])
        encoders[col] = le

    X = df_enc[FEATURE_COLS]
    y = df_enc["is_fraud"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Fraud is rare (~6%), so hum scale_pos_weight se model ko fraud class
    # par zyada dhyan dene ke liye tell karte hain.
    scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()

    print("🚀 Training XGBoost model...")
    model = xgb.XGBClassifier(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.08,
        scale_pos_weight=scale_pos_weight,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric="aucpr",
        random_state=42,
    )
    model.fit(X_train, y_train)

    # --- Validation ---
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    print("\n📊 Model Performance:")
    print(classification_report(y_test, y_pred, target_names=["Genuine", "Fraud"]))
    auc = roc_auc_score(y_test, y_prob)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    print(f"AUC: {auc:.4f} | Precision: {precision:.4f} | Recall: {recall:.4f}")

    # --- Save artifacts ---
    model.save_model(os.path.join(ARTIFACT_DIR, "fraud_model.json"))
    joblib.dump(encoders, os.path.join(ARTIFACT_DIR, "encoders.pkl"))

    metrics = {
        "auc": round(auc, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "trained_samples": len(X_train),
        "test_samples": len(X_test),
        "feature_cols": FEATURE_COLS,
        "categorical_cols": CATEGORICAL_COLS,
    }
    with open(os.path.join(ARTIFACT_DIR, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"\n✅ Model + encoders saved to {ARTIFACT_DIR}")


if __name__ == "__main__":
    main()