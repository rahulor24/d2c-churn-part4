import os
import joblib
import pandas as pd
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List

app = FastAPI(
    title="D2C Customer Churn Intelligence & Retention API",
    description="API for predicting 60-day customer churn and generating custom risk explanations.",
    version="1.0.0"
)

# Load model pipeline
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
if not os.path.exists(MODEL_PATH):
    raise RuntimeError(f"Serialized model not found at {MODEL_PATH}")

model_pipeline = joblib.load(MODEL_PATH)

# Decision threshold chosen for optimal business cost
DECISION_THRESHOLD = 0.10

# Input Pydantic Schemas
class CustomerFeatures(BaseModel):
    customer_id: str = Field(..., example="CUST01234")
    city_tier: str = Field(..., example="Tier 1")
    age_group: str = Field(..., example="25-34")
    acquisition_channel: str = Field(..., example="Instagram")
    loyalty_tier: Optional[str] = Field(None, example="Gold")
    preferred_category: str = Field(..., example="Skin Care")
    marketing_consent: str = Field(..., example="Yes")
    recency_days: float = Field(..., example=45.0)
    frequency_180d: float = Field(..., example=3.0)
    monetary_180d: float = Field(..., example=1500.0)
    return_rate_180d: float = Field(..., example=0.0)
    avg_discount_pct_180d: float = Field(..., example=0.20)
    avg_rating_180d: Optional[float] = Field(None, example=4.5)
    category_diversity_180d: float = Field(..., example=2.0)
    ticket_count_90d: float = Field(..., example=1.0)
    negative_ticket_rate_90d: float = Field(..., example=0.0)
    avg_resolution_hours_90d: float = Field(..., example=12.0)
    days_since_signup: float = Field(..., example=120.0)
    sessions_30d: float = Field(..., example=10.0)
    product_views_30d: float = Field(..., example=15.0)
    cart_adds_30d: float = Field(..., example=3.0)
    wishlist_adds_30d: float = Field(..., example=2.0)
    abandoned_carts_30d: float = Field(..., example=1.0)
    email_opens_30d: float = Field(..., example=4.0)
    campaign_clicks_30d: float = Field(..., example=2.0)
    last_visit_days_ago: float = Field(..., example=5.0)

class ChurnPredictionResponse(BaseModel):
    customer_id: str
    churn_probability: float
    predicted_class: int
    decision_threshold: float
    risk_level: str
    risk_explanation: str

# Helper to explain risk factors
def generate_risk_explanation(features: CustomerFeatures, prob: float) -> str:
    reasons = []
    if prob >= DECISION_THRESHOLD:
        if features.recency_days > 90:
            reasons.append(f"high recency of inactivity ({int(features.recency_days)} days since last purchase)")
        if features.last_visit_days_ago > 20:
            reasons.append(f"low website/app activity ({int(features.last_visit_days_ago)} days since last visit)")
        if features.ticket_count_90d >= 2 and features.negative_ticket_rate_90d > 0.5:
            reasons.append(f"recent customer service frictions ({int(features.ticket_count_90d)} support tickets with high negative sentiment)")
        if features.return_rate_180d >= 0.30:
            reasons.append(f"high return rate ({features.return_rate_180d*100:.1f}% of items returned)")
        if features.loyalty_tier in [None, "Not Enrolled", "Silver"] and features.sessions_30d <= 2:
            reasons.append("lack of active loyalty membership or app engagement")
            
        if not reasons:
            reasons.append("combination of low engagement and moderate inactivity")
            
        explanation = "Customer is at risk of churning due to " + ", ".join(reasons) + "."
    else:
        explanation = "Customer is active, engaged, and exhibits a low risk of churning."
    return explanation

@app.get("/health")
def health():
    return {"status": "healthy", "model_version": "1.0.0", "optimal_threshold": DECISION_THRESHOLD}

@app.post("/predict", response_model=ChurnPredictionResponse)
def predict_one(payload: CustomerFeatures):
    try:
        # Convert Pydantic model to Pandas DataFrame
        data_dict = payload.model_dump()
        input_df = pd.DataFrame([data_dict])
        
        # loyalty_tier column must be processed in the same way as training
        if input_df["loyalty_tier"].iloc[0] is None:
            input_df["loyalty_tier"] = "Not Enrolled"
            
        # Run model inference
        prob = float(model_pipeline.predict_proba(input_df)[0, 1])
        pred_class = 1 if prob >= DECISION_THRESHOLD else 0
        
        # Risk level mapping
        if prob < 0.10:
            risk_level = "Low"
        elif prob < 0.40:
            risk_level = "Medium"
        else:
            risk_level = "High"
            
        explanation = generate_risk_explanation(payload, prob)
        
        return ChurnPredictionResponse(
            customer_id=payload.customer_id,
            churn_probability=round(prob, 4),
            predicted_class=pred_class,
            decision_threshold=DECISION_THRESHOLD,
            risk_level=risk_level,
            risk_explanation=explanation
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/batch_predict", response_model=List[ChurnPredictionResponse])
def predict_batch(payload: List[CustomerFeatures]):
    try:
        results = []
        for cust in payload:
            res = predict_one(cust)
            results.append(res)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")
