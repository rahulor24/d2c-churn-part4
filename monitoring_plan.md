# Production Monitoring & Responsible Use Plan

This document details the production monitoring strategy and responsible-use guidelines for the **D2C Customer Churn Prediction Service**.

---

## 1. Production Monitoring Strategy

To ensure model accuracy and system reliability post-deployment, we will monitor five key areas:

### A. Data Drift Monitoring
* **Metrics:** Compute the **Population Stability Index (PSI)** and run **Kolmogorov-Smirnov (KS) tests** weekly on features like `recency_days`, `sessions_30d`, and `monetary_180d`.
* **Action:** Compare the baseline distribution of the features in the training dataset against the distributions of live payloads. A PSI $> 0.2$ indicates significant data drift.

### B. Prediction Distribution Tracking
* **Metrics:** Monitor the **average predicted churn rate** and the **rate of high-risk flags** on a daily and weekly basis.
* **Action:** If the proportion of customers predicted to churn spikes suddenly (e.g., jumps from 40% to 80% without operational changes), it indicates pipeline corruption or model instability.

### C. Business Outcome Monitoring
* **Metrics:** Monitor the **retention rate of targeted groups** compared to a randomized control group (A/B testing).
* **Action:** Track total campaign spend vs. saved customer lifetime value (CLV) to measure the campaign's return on investment (ROI).

### D. System Performance & API Health
* **Metrics:** Monitor API request latency (p95 latency should remain $< 100$ms), uptime, and the count of 5xx server errors or 4xx validation errors.

### E. Retraining Triggers
The model should be retrained when any of the following triggers occur:
1. **Performance Degradation:** Model recall falls below **80%** on ground-truth outcomes.
2. **Feature Drift:** PSI exceeds **0.2** for core features (`recency_days` or `last_visit_days_ago`) for two consecutive weeks.
3. **Temporal Schedule:** Retrain automatically every **30 days** using the latest transaction and web event snapshots.

---

## 2. Responsible Use Guidelines

The retention team should strictly adhere to the following rules when utilizing the API outputs:

### Do's (Appropriate Usage)
* **Proactive Service Remediation:** Use high-risk flags to trigger outbound support calls to resolve outstanding issues or waive shipping/return fees.
* **Positive Retention Incentives:** Use risk flags to distribute win-back offers (such as exclusive loyalty discounts, early access, or surprise gifts).
* **Loyalty Upselling:** Target medium-risk customers with campaigns encouraging them to enroll in the loyalty tier.

### Don'ts (Inappropriate Usage)
* **Punitive Action:** Never use churn predictions to restrict service, lower loyalty levels, or increase prices for high-risk customers.
* **Marketing Fatigue:** Do not spam high-risk customers with daily promotional emails. This increases unsubscribe rates and accelerates churn.
* **Diluting Margins (Generic Discounts):** Do not send standard discounts to low-risk customers (such as Champions), as this unnecessarily dilutes margins.
