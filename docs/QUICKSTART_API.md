# FastAPI Quick Start Guide

## ⚡ Get Running in 5 Minutes

### Step 1: Install Dependencies
```bash
cd /home/ubuntu/Desktop/demo
pip install -r requirements_api.txt
```

### Step 2: Start FastAPI Server
```bash
python bank_loan_api.py
```

Output should show:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 3: Visit API Documentation
Open in browser:
```
http://localhost:8000/docs
```

You'll see the interactive Swagger UI with all endpoints.

### Step 4: Test Create Application
In Swagger UI or use cURL:

```bash
curl -X POST http://localhost:8000/api/applications \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APPL-TEST-001",
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 300000,
    "tenure_months": 60,
    "existing_liabilities": 50000,
    "location": "San Francisco, CA"
  }'
```

Expected Response (201 Created):
```json
{
  "application_id": "APPL-TEST-001",
  "status": "approved",
  "metrics": {
    "income_stability": {"score": 75.0},
    "employment_risk": {"level": "Low"},
    "credit_summary": {"category": "Excellent"}
  }
}
```

### Step 5: Start Streamlit Frontend
In another terminal:
```bash
streamlit run loan_chatbot.py
```

Opens at: `http://localhost:8501`

---

## 🎯 Common Operations

### List All Applications
```bash
curl "http://localhost:8000/api/applications?limit=10"
```

### Filter by Status
```bash
curl "http://localhost:8000/api/applications?status=approved"
```

### Get Specific Application
```bash
curl "http://localhost:8000/api/applications/APPL-TEST-001"
```

### Validate Data (Dry-Run)
```bash
curl -X POST http://localhost:8000/api/applications/validate \
  -H "Content-Type: application/json" \
  -d '{...}'
```

### Get Assessment
```bash
curl -X POST http://localhost:8000/api/applications/assess \
  -H "Content-Type: application/json" \
  -d '{...}'
```

---

## 📊 API Endpoints (8 Total)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | /api/applications | Create |
| GET | /api/applications/{id} | Retrieve |
| GET | /api/applications | List |
| PUT | /api/applications/{id} | Update |
| DELETE | /api/applications/{id} | Delete |
| POST | /api/applications/validate | Validate |
| POST | /api/applications/assess | Assess |
| GET | /health | Health Check |

---

## 🐛 Troubleshooting

### "Port 8000 already in use"
```bash
# Use different port
uvicorn bank_loan_api:app --port 8001
```

### "Cannot find module 'fastapi'"
```bash
# Install dependencies
pip install -r requirements_api.txt
```

### API not responding from Streamlit
```bash
# Check if API is running
curl http://localhost:8000/health

# Update .env
export API_BASE_URL=http://localhost:8000
```

---

## 📚 Documentation

- **Interactive Docs**: http://localhost:8000/docs
- **Setup Guide**: See FASTAPI_SETUP.md
- **Full Summary**: See FASTAPI_IMPLEMENTATION_SUMMARY.md

---

## ✅ Verification

API is working if:
- ✅ Swagger UI loads at `/docs`
- ✅ GET `/health` returns 200 OK
- ✅ POST `/api/applications` creates record
- ✅ Streamlit form submission succeeds

---

## 🚀 Next Steps

1. Create test applications via API
2. Try different loan profiles
3. Monitor API logs for insights
4. Integrate with production systems
5. Add authentication if needed
