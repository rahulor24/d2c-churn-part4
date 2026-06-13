# Part 4: FastAPI Churn Scoring Service & Reproducible ML Workflow

This folder contains the deliverables for Part 4 of the Capstone Project: **D2C Customer Churn Intelligence & Retention API**.

## Overview
The goal of this part is to package the trained churn prediction pipeline (XGBoost) as a production-ready web service using FastAPI, equipped with Pydantic schema validation, unit tests, and Docker deployment capability.

---

## Directory Structure
* `app/main.py`: FastAPI application containing endpoint definitions (`health`, `predict`, `batch_predict`), Pydantic validation schemas, and risk explanation logic.
* `app/model.pkl`: Serialized XGBoost classification pipeline.
* `tests/test_api.py`: Automated unit tests using `pytest` verifying healthy endpoint responses, validation error handling, single prediction, and batch prediction.
* `monitoring_plan.md`: Production monitoring plan and responsible-use guidelines.
* `Dockerfile`: Containerization setup for the API.
* `requirements.txt`: Python package dependencies.

---

## API Endpoints

### 1. `GET /health`
Returns service status, model version, and the optimal business threshold (set at `0.10`).

### 2. `POST /predict`
Performs churn probability prediction and risk explanation for a single customer payload.

### 3. `POST /batch_predict`
Accepts a JSON array of customer payloads and returns predictions for all of them.

---

## Running Instructions

### 1. Run Locally (Uvicorn)
Install requirements:
```bash
pip install -r requirements.txt
```
Start the FastAPI server:
```bash
uvicorn app.main:app --reload
```
The interactive Swagger UI documentation will be available at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 2. Run Tests
Execute the unit tests using `pytest`:
```bash
python -m pytest tests/test_api.py
```

### 3. Run with Docker
Build the Docker image:
```bash
docker build -t churn-api .
```
Run the Docker container:
```bash
docker run -d -p 8000:8000 churn-api
```
The API will be accessible at: [http://localhost:8000/docs](http://localhost:8000/docs)
