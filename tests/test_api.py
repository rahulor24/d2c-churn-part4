import sys
import os
from fastapi.testclient import TestClient

# Ensure the root of Part 4 is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app

client = TestClient(app)

valid_payload = {
    "customer_id": "CUST09999",
    "city_tier": "Tier 1",
    "age_group": "25-34",
    "acquisition_channel": "Instagram",
    "loyalty_tier": "Gold",
    "preferred_category": "Skin Care",
    "marketing_consent": "Yes",
    "recency_days": 15.0,
    "frequency_180d": 4.0,
    "monetary_180d": 2500.0,
    "return_rate_180d": 0.0,
    "avg_discount_pct_180d": 0.10,
    "avg_rating_180d": 4.5,
    "category_diversity_180d": 2.0,
    "ticket_count_90d": 0.0,
    "negative_ticket_rate_90d": 0.0,
    "avg_resolution_hours_90d": 0.0,
    "days_since_signup": 120.0,
    "sessions_30d": 12.0,
    "product_views_30d": 20.0,
    "cart_adds_30d": 4.0,
    "wishlist_adds_30d": 2.0,
    "abandoned_carts_30d": 0.0,
    "email_opens_30d": 5.0,
    "campaign_clicks_30d": 3.0,
    "last_visit_days_ago": 3.0
}

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["optimal_threshold"] == 0.10

def test_predict_single():
    response = client.post("/predict", json=valid_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == "CUST09999"
    assert "churn_probability" in data
    assert "predicted_class" in data
    assert "risk_level" in data
    assert "risk_explanation" in data

def test_predict_invalid_input():
    invalid_payload = valid_payload.copy()
    del invalid_payload["recency_days"] # missing required field
    response = client.post("/predict", json=invalid_payload)
    assert response.status_code == 422 # unprocessable entity validation error

def test_batch_predict():
    payloads = [
        valid_payload,
        {**valid_payload, "customer_id": "CUST08888", "recency_days": 120.0, "last_visit_days_ago": 45.0}
    ]
    response = client.post("/batch_predict", json=payloads)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["customer_id"] == "CUST09999"
    assert data[1]["customer_id"] == "CUST08888"
    assert data[1]["predicted_class"] == 1 # CUST08888 has high recency, should predict churn
