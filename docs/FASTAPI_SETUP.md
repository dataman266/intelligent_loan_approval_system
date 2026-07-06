# FastAPI Backend Setup Guide

## Overview
FastAPI REST API backend for Bank Loan Agent providing professional REST endpoints for loan application management.

## Architecture

```
┌─────────────────────────────────────────┐
│   Streamlit Frontend (loan_chatbot.py)  │
│   - User Interface                      │
│   - HTTP Calls to Backend               │
└──────────────────┬──────────────────────┘
                   │ HTTP Requests/Responses
                   │
┌──────────────────┴──────────────────────┐
│      FastAPI Backend (bank_loan_api.py) │
│   - Business Logic                      │
│   - Validation & Scoring                │
│   - REST Endpoints                      │
│   - MCP Integration                     │
└──────────────────┬──────────────────────┘
                   │ MCP Calls
                   │
┌──────────────────┴──────────────────────┐
│    MCP_ApplicantDB (applicant-db-mcp)   │
│   - Database Operations                 │
└──────────────────┬──────────────────────┘
                   │ SQL Queries
                   │
            MySQL Database
```

## Installation

### 1. Install Dependencies
```bash
cd /home/ubuntu/Desktop/demo
pip install -r requirements_api.txt
```

### 2. Verify Installation
```bash
python -c "import fastapi; import uvicorn; print('✓ FastAPI installed')"
```

## Starting the API Server

### Development Mode (with auto-reload)
```bash
cd /home/ubuntu/Desktop/demo
python bank_loan_api.py
```

Or using uvicorn directly:
```bash
uvicorn bank_loan_api:app --host 0.0.0.0 --port 8000 --reload
```

### Production Mode (without auto-reload)
```bash
uvicorn bank_loan_api:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### Base URL
```
http://localhost:8000
```

### Interactive API Documentation
Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## Endpoints Reference

### 1. Create Application
```http
POST /api/applications
Content-Type: application/json

{
  "applicant_id": "APPL-001",
  "age": 35,
  "income": 75000,
  "employment_type": "Salaried",
  "credit_score": 750,
  "loan_amount": 300000,
  "tenure_months": 60,
  "existing_liabilities": 50000,
  "location": "San Francisco, CA"
}
```

**Response (201 Created):**
```json
{
  "application_id": "APPL-001",
  "application_number": "APP-APPL-001",
  "status": "approved",
  "metrics": {
    "income_stability": {
      "score": 75,
      "description": "Stable salaried income"
    },
    "employment_risk": {
      "level": "Low",
      "score": 0.2
    },
    "credit_summary": {
      "category": "Excellent",
      "description": "Minimal credit risk",
      "risk": 0.1
    },
    "completeness_percentage": 100
  }
}
```

### 2. Get Application
```http
GET /api/applications/APPL-001
```

**Response (200 OK):**
```json
{
  "id": 1,
  "application_id": "APPL-001",
  "applicant_id": "APPL-001",
  "age": 35,
  "income": 75000,
  "status": "approved",
  ...
}
```

### 3. List Applications
```http
GET /api/applications?status=approved&limit=10&offset=0
```

**Query Parameters:**
- `status` (optional): pending/approved/rejected
- `employment_type` (optional): employment type
- `location` (optional): location
- `credit_score_min` (optional): minimum credit score
- `credit_score_max` (optional): maximum credit score
- `limit` (optional): results per page (default: 50)
- `offset` (optional): pagination offset (default: 0)

**Response (200 OK):**
```json
{
  "success": true,
  "data": [...],
  "total_count": 42,
  "returned_count": 10,
  "limit": 10,
  "offset": 0
}
```

### 4. Update Application
```http
PUT /api/applications/APPL-001
Content-Type: application/json

{
  "status": "approved",
  "approval_probability": 0.92,
  "approval_reason": "Strong profile"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "application_id": "APPL-001",
  "status": "approved",
  ...
}
```

### 5. Delete Application
```http
DELETE /api/applications/APPL-001
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Application deleted successfully",
  "application_id": "APPL-001"
}
```

### 6. Validate Application (Dry-Run)
```http
POST /api/applications/validate
Content-Type: application/json

{
  "applicant_id": "APPL-002",
  "age": 28,
  ...
}
```

**Response (200 OK):**
```json
{
  "is_valid": true,
  "errors": {},
  "warnings": [],
  "completeness_percentage": 100,
  "missing_fields": [],
  "invalid_fields": []
}
```

### 7. Assess Application
```http
POST /api/applications/assess
Content-Type: application/json

{
  "applicant_id": "APPL-003",
  "age": 35,
  ...
}
```

**Response (200 OK):**
```json
{
  "income_stability_score": 75,
  "income_stability_description": "Stable salaried income",
  "employment_risk_level": "Low",
  "employment_risk_score": 0.2,
  "credit_summary": {...},
  "weighted_approval_score": 0.35,
  "decision": "approved",
  "debt_to_income_ratio": 8.0
}
```

## Integration with Streamlit

Update loan_chatbot.py to call API:

```python
# Call API to create application
response = call_api("POST", "/api/applications", data=app_data)

if response.get("success"):
    st.success(f"Application Status: {response['status']}")
else:
    st.error(f"Error: {response.get('error')}")
```

## HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 201 | Created - Resource created successfully |
| 400 | Bad Request - Validation error |
| 404 | Not Found - Resource not found |
| 409 | Conflict - Duplicate applicant |
| 500 | Server Error - Internal error |

## Error Handling

### Validation Error (400)
```json
{
  "detail": {
    "errors": {
      "age": "Age must be between 18 and 100",
      "credit_score": "Credit score must be between 300 and 850"
    },
    "message": "Application validation failed"
  }
}
```

### Not Found Error (404)
```json
{
  "detail": {
    "error": "Application not found"
  }
}
```

### Duplicate Error (409)
```json
{
  "detail": {
    "error": "Applicant already has an active application"
  }
}
```

## Configuration

### Environment Variables
Create `.env` file:
```
API_BASE_URL=http://localhost:8000
API_TIMEOUT=30
ANTHROPIC_API_KEY=your_key_here
ANTHROPIC_BASE_URL=your_base_url
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_db_password_here
DB_NAME=test_db
```

### API Settings
Edit `bank_loan_api.py`:
- **Host**: `0.0.0.0` (listen on all interfaces)
- **Port**: `8000` (change with --port flag)
- **Workers**: 1 for dev, 4+ for production
- **Reload**: `True` for development

## Testing with cURL

### Create Application
```bash
curl -X POST http://localhost:8000/api/applications \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "TEST-001",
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

### Get Application
```bash
curl http://localhost:8000/api/applications/TEST-001
```

### List Applications
```bash
curl "http://localhost:8000/api/applications?status=approved&limit=5"
```

### Validate Application
```bash
curl -X POST http://localhost:8000/api/applications/validate \
  -H "Content-Type: application/json" \
  -d '{...}'
```

## Testing with Python

```python
import requests

# Create application
response = requests.post(
    "http://localhost:8000/api/applications",
    json={
        "applicant_id": "TEST-001",
        "age": 35,
        "income": 75000,
        "employment_type": "Salaried",
        "credit_score": 750,
        "loan_amount": 300000,
        "tenure_months": 60,
        "existing_liabilities": 50000,
        "location": "San Francisco, CA"
    }
)

print(response.status_code)
print(response.json())
```

## Testing with Postman

1. Import OpenAPI schema: http://localhost:8000/openapi.json
2. Or manually create requests using the endpoints above
3. Set Content-Type header to application/json

## Logs

View API logs:
```bash
# Following logs in real-time
tail -f /tmp/api.log
```

Logs include:
- Request timestamps
- HTTP methods and endpoints
- Status codes
- Processing times
- Errors and warnings

## Performance Tips

1. **Connection pooling**: Handled by requests library
2. **Async endpoints**: All endpoints are async-ready
3. **Database indexing**: Ensure indexes on frequently queried fields
4. **Rate limiting**: Can be added with `slowapi` library
5. **Caching**: Can be added with Redis for frequently accessed data

## Troubleshooting

### "Connection refused" to API
```
Error: Cannot connect to API at http://localhost:8000
```
**Solution**: Ensure FastAPI is running on port 8000
```bash
ps aux | grep bank_loan_api.py
```

### "Port 8000 already in use"
```
OSError: [Errno 48] Address already in use
```
**Solution**: Use different port
```bash
uvicorn bank_loan_api:app --port 8001
```

### Validation errors not showing
**Solution**: Check API response format and ensure Streamlit is parsing errors correctly

### MCP connection errors
**Solution**: Ensure MCP_ApplicantDB server is running and accessible

## Production Deployment

### Using Gunicorn (ASGI-compatible)
```bash
pip install gunicorn
gunicorn bank_loan_api:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Using Docker
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements_api.txt .
RUN pip install -r requirements_api.txt
COPY . .
CMD ["uvicorn", "bank_loan_api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment for Production
```
API_BASE_URL=https://api.example.com
DEBUG=false
LOG_LEVEL=info
WORKERS=4
```

## Features

✅ **RESTful Design**: Standard HTTP methods and status codes
✅ **Pydantic Validation**: Automatic request/response validation
✅ **OpenAPI Documentation**: Auto-generated Swagger UI
✅ **CORS Support**: Cross-origin requests enabled
✅ **Error Handling**: Detailed error messages
✅ **Async Processing**: FastAPI async/await support
✅ **Logging**: Comprehensive request/response logging
✅ **Business Logic**: All scoring and validation functions
✅ **MCP Integration**: Seamless database operations
✅ **Type Hints**: Full Python type annotations

## Security

- ✅ Input validation on all endpoints
- ✅ SQL injection prevention (parameterized queries via MCP)
- ✅ No sensitive data in logs
- ✅ CORS properly configured
- ✅ Error messages don't leak system details
- ⚠️ TODO: Add authentication (JWT tokens)
- ⚠️ TODO: Add rate limiting
- ⚠️ TODO: Add HTTPS support

## Next Steps

1. Start FastAPI server: `python bank_loan_api.py`
2. Visit API docs: http://localhost:8000/docs
3. Test endpoints with Swagger UI
4. Run Streamlit app: `streamlit run loan_chatbot.py`
5. Monitor logs and errors
6. Integrate MCP_ApplicantDB for persistence
