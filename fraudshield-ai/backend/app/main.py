"""
main.py
-------
FraudShield AI backend — FastAPI app.

Endpoints:
  POST /api/v1/transactions      -> naya transaction submit + fraud predict
  GET  /api/v1/alerts            -> saare alerts (fraud/review flagged txns)
  GET  /api/v1/customer/{id}     -> ek customer ki risk history
  GET  /api/v1/dashboard/stats   -> dashboard summary (trends, heat map data)
  POST /api/v1/cases/{txn_id}    -> investigation case create/update
  GET  /api/v1/model/metrics     -> model performance (accuracy, AUC, etc.)

Run:  uvicorn app.main:app --reload --port 8000
"""

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import uuid
import datetime
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import init_db, get_db, Transaction, Investigation
from app.schemas import TransactionInput, TransactionResult, CaseUpdate
from app.ml.predict import predictor

app = FastAPI(
    title="FraudShield AI",
    description="AI-Powered Financial Fraud Detection System — API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # demo project — production mein specific origins allow karenge
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


def decide_status(risk_level: str) -> str:
    """PRD 'Decision Engine' -> Approve / Review / Block."""
    return {"Critical": "Blocked", "High": "Review", "Medium": "Review", "Low": "Approved"}[risk_level]


# ---------------------------------------------------------------------------
# 1. Transaction API
# ---------------------------------------------------------------------------
@app.post("/api/v1/transactions", response_model=TransactionResult)
def create_transaction(txn: TransactionInput, db: Session = Depends(get_db)):
    result = predictor.predict(txn.dict())
    txn_id = f"TXN{uuid.uuid4().hex[:10].upper()}"
    status = decide_status(result["risk_level"])

    db_txn = Transaction(
        transaction_id=txn_id,
        customer_id=txn.customer_id,
        amount=txn.amount,
        currency="INR",
        merchant_category=txn.merchant_category,
        country=txn.country,
        payment_type=txn.payment_type,
        txn_hour=txn.txn_hour,
        is_new_device=txn.is_new_device,
        distance_from_home_km=txn.distance_from_home_km,
        risk_score=result["risk_score"],
        prediction=result["prediction"],
        risk_level=result["risk_level"],
        status=status,
        explanation=result["explanation"],
    )
    db.add(db_txn)
    db.commit()

    return TransactionResult(
        transaction_id=txn_id,
        risk_score=result["risk_score"],
        prediction=result["prediction"],
        confidence=result["confidence"],
        risk_level=result["risk_level"],
        top_reasons=result["top_reasons"],
        explanation=result["explanation"],
        status=status,
    )


# ---------------------------------------------------------------------------
# 2. Alerts API
# ---------------------------------------------------------------------------
@app.get("/api/v1/alerts")
def get_alerts(risk_level: str | None = None, limit: int = 50, db: Session = Depends(get_db)):
    query = db.query(Transaction).filter(Transaction.risk_level.in_(["Medium", "High", "Critical"]))
    if risk_level:
        query = query.filter(Transaction.risk_level == risk_level)
    alerts = query.order_by(Transaction.created_at.desc()).limit(limit).all()
    return [
        {
            "transaction_id": a.transaction_id,
            "customer_id": a.customer_id,
            "amount": a.amount,
            "risk_score": a.risk_score,
            "risk_level": a.risk_level,
            "status": a.status,
            "explanation": a.explanation,
            "created_at": a.created_at,
        }
        for a in alerts
    ]


# ---------------------------------------------------------------------------
# 3. Customer Risk API
# ---------------------------------------------------------------------------
@app.get("/api/v1/customer/{customer_id}")
def get_customer_risk(customer_id: str, db: Session = Depends(get_db)):
    txns = db.query(Transaction).filter(Transaction.customer_id == customer_id).all()
    if not txns:
        raise HTTPException(status_code=404, detail="Customer not found / no transactions yet")

    fraud_count = sum(1 for t in txns if t.prediction == "Fraud")
    return {
        "customer_id": customer_id,
        "total_transactions": len(txns),
        "fraud_flagged": fraud_count,
        "avg_risk_score": round(sum(t.risk_score for t in txns) / len(txns), 2),
        "last_transactions": [
            {"transaction_id": t.transaction_id, "amount": t.amount,
             "risk_score": t.risk_score, "status": t.status, "created_at": t.created_at}
            for t in sorted(txns, key=lambda x: x.created_at, reverse=True)[:10]
        ],
    }


# ---------------------------------------------------------------------------
# 4. Dashboard Stats API
# ---------------------------------------------------------------------------
@app.get("/api/v1/dashboard/stats")
def dashboard_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(Transaction.transaction_id)).scalar() or 0
    blocked = db.query(func.count(Transaction.transaction_id)).filter(Transaction.status == "Blocked").scalar() or 0
    fraud_amount = db.query(func.sum(Transaction.amount)).filter(Transaction.prediction == "Fraud").scalar() or 0
    avg_risk = db.query(func.avg(Transaction.risk_score)).scalar() or 0

    level_counts = {}
    for level in ["Low", "Medium", "High", "Critical"]:
        level_counts[level] = db.query(func.count(Transaction.transaction_id)).filter(
            Transaction.risk_level == level
        ).scalar() or 0

    return {
        "total_transactions": total,
        "blocked_transactions": blocked,
        "total_fraud_amount": round(fraud_amount, 2),
        "avg_risk_score": round(avg_risk, 2),
        "risk_level_breakdown": level_counts,
        "detection_accuracy": predictor.metrics.get("precision", 0) * 100,
    }


# ---------------------------------------------------------------------------
# 5. Case Management API
# ---------------------------------------------------------------------------
@app.post("/api/v1/cases/{transaction_id}")
def upsert_case(transaction_id: str, update: CaseUpdate, db: Session = Depends(get_db)):
    txn = db.query(Transaction).filter(Transaction.transaction_id == transaction_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    case = db.query(Investigation).filter(Investigation.transaction_id == transaction_id).first()
    if not case:
        case = Investigation(
            case_id=f"CASE{uuid.uuid4().hex[:8].upper()}",
            transaction_id=transaction_id,
        )
        db.add(case)

    if update.analyst:
        case.analyst = update.analyst
    if update.notes:
        case.notes = (case.notes or "") + f"\n[{datetime.datetime.utcnow()}] {update.notes}"
    if update.resolution:
        case.resolution = update.resolution
        if "Confirmed Fraud" in update.resolution:
            txn.status = "Blocked"
        elif "False Positive" in update.resolution:
            txn.status = "Approved"

    db.commit()
    return {"case_id": case.case_id, "resolution": case.resolution, "analyst": case.analyst}


# ---------------------------------------------------------------------------
# 6. Model Metrics API
# ---------------------------------------------------------------------------
@app.get("/api/v1/model/metrics")
def model_metrics():
    return predictor.metrics


@app.get("/")
def root():
    return {"status": "FraudShield AI backend running", "docs": "/docs"}