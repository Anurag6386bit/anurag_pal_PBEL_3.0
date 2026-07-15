"""
predict.py
----------
Ye module trained model ko load karta hai aur ek naye transaction ke liye:
  1. Fraud probability (risk_score) predict karta hai
  2. SHAP values use karke bataता hai KYUN wo transaction risky laga
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
import xgboost as xgb
import shap

BASE_DIR = os.path.dirname(__file__)
ARTIFACT_DIR = os.path.join(BASE_DIR, "artifacts")

FEATURE_COLS = [
    "amount", "merchant_category", "country", "payment_type", "txn_hour",
    "is_new_device", "time_since_last_txn_min", "txn_count_last_1hr",
    "distance_from_home_km",
]
CATEGORICAL_COLS = ["merchant_category", "country", "payment_type"]

# Human-friendly labels for SHAP explanations (dashboard pe dikhane ke liye)
FEATURE_LABELS = {
    "amount": "Transaction amount",
    "merchant_category": "Merchant category",
    "country": "Transaction country",
    "payment_type": "Payment method",
    "txn_hour": "Time of transaction",
    "is_new_device": "New/unrecognized device",
    "time_since_last_txn_min": "Time since last transaction",
    "txn_count_last_1hr": "Transaction frequency (last 1hr)",
    "distance_from_home_km": "Distance from usual location",
}


class FraudPredictor:
    def __init__(self):
        self.model = xgb.XGBClassifier()
        self.model.load_model(os.path.join(ARTIFACT_DIR, "fraud_model.json"))
        self.encoders = joblib.load(os.path.join(ARTIFACT_DIR, "encoders.pkl"))
        self.explainer = shap.TreeExplainer(self.model)

        with open(os.path.join(ARTIFACT_DIR, "metrics.json")) as f:
            self.metrics = json.load(f)

    def _encode(self, txn: dict) -> pd.DataFrame:
        """Raw transaction dict ko model-ready encoded row mein convert karta hai."""
        row = {}
        for col in FEATURE_COLS:
            val = txn.get(col)
            if col in CATEGORICAL_COLS:
                le = self.encoders[col]
                # Agar naya/unseen category aaye, to safe fallback use karte hain
                val = val if val in le.classes_ else le.classes_[0]
                val = le.transform([val])[0]
            row[col] = val
        return pd.DataFrame([row])[FEATURE_COLS]

    def _risk_level(self, score: float) -> str:
        if score >= 80:
            return "Critical"
        elif score >= 60:
            return "High"
        elif score >= 30:
            return "Medium"
        return "Low"

    def predict(self, txn: dict) -> dict:
        X = self._encode(txn)
        proba = float(self.model.predict_proba(X)[0][1])
        risk_score = round(proba * 100, 2)
        prediction = "Fraud" if proba >= 0.5 else "Genuine"

        # --- SHAP explanation: top contributing features ---
        shap_values = self.explainer.shap_values(X)
        shap_row = shap_values[0] if isinstance(shap_values, np.ndarray) else shap_values.values[0]

        contributions = []
        for i, col in enumerate(FEATURE_COLS):
            contributions.append({
                "feature": FEATURE_LABELS.get(col, col),
                "value": txn.get(col),
                "impact": round(float(shap_row[i]), 4),
            })
        # Sabse zyada fraud-risk badhane wale features top pe
        contributions.sort(key=lambda x: x["impact"], reverse=True)
        top_reasons = [c for c in contributions if c["impact"] > 0][:4]
        if not top_reasons:
            top_reasons = contributions[:2]

        explanation_text = self._build_explanation(prediction, top_reasons)

        return {
            "risk_score": risk_score,
            "prediction": prediction,
            "confidence": round(max(proba, 1 - proba) * 100, 2),
            "risk_level": self._risk_level(risk_score),
            "top_reasons": top_reasons,
            "explanation": explanation_text,
        }

    def _build_explanation(self, prediction, top_reasons):
        if prediction == "Genuine" or not top_reasons:
            return "Transaction matches customer's normal behavior pattern."
        reason_texts = [r["feature"].lower() for r in top_reasons[:3]]
        return f"Flagged mainly due to: {', '.join(reason_texts)}."


# Singleton instance — module import hote hi ek baar load hoga
predictor = FraudPredictor()