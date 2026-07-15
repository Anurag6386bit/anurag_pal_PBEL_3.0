"""
schemas.py
----------
Pydantic models — API request/response ke liye validation (PRD "APIs" section
ke Transaction API input/output format follow karte hue).
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class TransactionInput(BaseModel):
    customer_id: str = Field(..., example="CUST00042")
    amount: float = Field(..., gt=0, example=45000)
    merchant_category: str = Field(..., example="electronics")
    country: str = Field(default="IN", example="IN")
    payment_type: str = Field(default="card", example="card")
    txn_hour: int = Field(..., ge=0, le=23, example=2)
    is_new_device: int = Field(default=0, ge=0, le=1)
    time_since_last_txn_min: float = Field(default=120.0)
    txn_count_last_1hr: int = Field(default=0, ge=0)
    distance_from_home_km: float = Field(default=5.0, ge=0)


class ReasonItem(BaseModel):
    feature: str
    value: float | int | str
    impact: float


class TransactionResult(BaseModel):
    transaction_id: str
    risk_score: float
    prediction: str
    confidence: float
    risk_level: str
    top_reasons: List[ReasonItem]
    explanation: str
    status: str


class CaseUpdate(BaseModel):
    analyst: Optional[str] = None
    notes: Optional[str] = None
    resolution: Optional[str] = None