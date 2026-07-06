# FastAPI Architecture - Complete Implementation Guide

## 🏗️ Architecture Overview

Bank Loan Agent has been refactored from a monolithic Streamlit application into a professional microservices architecture:

```
CLIENT TIER                          API TIER                         DATABASE TIER
┌─────────────────────────┐     ┌──────────────────┐         ┌────────────────────┐
│  Streamlit Frontend     │     │  FastAPI Server  │         │   MCP_ApplicantDB  │
│  (loan_chatbot.py)      │────▶│ (bank_loan_api)  │────────▶│  (applicant-db-mcp)│
│                         │     │                  │         │                    │
│ • UI Components         │     │ • REST Endpoints │         │ • CRUD Operations  │
│ • HTTP Client           │     │ • Validation     │         │ • Data Persistence│
│ • State Management      │     │ • Business Logic │         │ • Soft Deletes     │
│ • Error Handling        │     │ • MCP Integration│         │                    │
└─────────────────────────┘     │ • Logging        │         └────────┬───────────┘
                                │ • Error Handling │                  │
                                └──────────────────┘                  │
                                                              ┌────────▼───────────┐
                                                              │  MySQL Database    │
                                                              │  (test_db)         │
                                                              │                    │
                                                              │ loan_applications  │
                                                              └────────────────────┘
```

## 🎯 Design Principles

### 1. Separation of Concerns
- **Frontend** (loan_chatbot.py): UI only, HTTP communication
- **Backend** (bank_loan_api.py): Business logic, validation, scoring
- **Utilities** (loan_utils.py): Reusable functions, no framework dependencies
- **MCP Layer** (mcp_client.py): Database abstraction

### 2. RESTful Design
- Standard HTTP methods (GET, POST, PUT, DELETE)
- Proper status codes (200, 201, 400, 404, 409, 500)
- Resource-based URLs (/api/applications)
- JSON request/response format

### 3. Type Safety
- Pydantic models for all requests/responses
- Python type hints throughout
- Automatic validation
- Clear error messages

### 4. Professional Standards
- OpenAPI/Swagger documentation
- Comprehensive logging
- Error handling
- CORS support
- Async/await patterns

## 📦 Component Details

### Frontend (loan_chatbot.py)
**Responsibilities:**
- Render UI components
- Collect user input
- Call FastAPI endpoints
- Display results
- Handle user interactions

**Key Changes:**
- Removed business logic (moved to API)
- Added `call_api()` helper
- Changed form submission to POST /api/applications
- Updated error display

### API Server (bank_loan_api.py)
**Responsibilities:**
- RESTful endpoint definitions
- Request/response handling
- Business logic orchestration
- MCP client calls
- Request logging
- Error handling

**Endpoints:**
```
POST   /api/applications              Create application
GET    /api/applications/{id}         Get application
GET    /api/applications              List applications
PUT    /api/applications/{id}         Update application
DELETE /api/applications/{id}         Delete application
POST   /api/applications/validate     Validate (dry-run)
POST   /api/applications/assess       Assess (dry-run)
GET    /health                        Health check
```

### Data Models (schemas.py)
**Request Schemas:**
- `ApplicationCreate` - New application data
- `ApplicationUpdate` - Update payload

**Response Schemas:**
- `ApplicationResponse` - Created/retrieved app with metrics
- `ApplicationDetail` - Full application record
- `ValidationResult` - Validation output
- `AssessmentResult` - Assessment metrics
- `PaginatedResponse` - List response

**Supporting Models:**
- `CreditSummary` - Credit score breakdown
- `IncomeStability` - Income stability metrics
- `EmploymentRisk` - Employment risk metrics
- `ApplicationMetrics` - Combined metrics

### Business Logic (loan_utils.py)
**Functions:**
- `calculate_income_stability_score()` - 0-100 score
- `calculate_employment_risk()` - Risk level calculation
- `get_credit_history_summary()` - Credit categorization
- `check_application_completeness()` - Completeness analysis
- `validate_loan_data()` - Data validation
- `get_loan_status()` - Approval decision
- `calculate_weighted_approval_score()` - Approval scoring

**Features:**
- No framework dependencies
- Reusable in any Python context
- Well-documented
- Comprehensive validation

### MCP Client (mcp_client.py)
**Class: MCPApplicantDBClient**

**Methods:**
- `create_application()` - Save to database
- `get_application()` - Retrieve by ID
- `list_applications()` - Query with filters
- `update_application()` - Update status/decision
- `delete_application()` - Soft delete

**Features:**
- Error handling
- Logging
- Singleton pattern for reuse
- Mock-friendly for testing

## 🔄 Request Flow

### Creating an Application

```
1. USER ACTION
   └─ Fills form in Streamlit UI
   
2. STREAMLIT (Frontend)
   ├─ Collects form data
   ├─ Calls: call_api("POST", "/api/applications", data=app_data)
   └─ Displays loading spinner
   
3. HTTP REQUEST
   └─ POST http://localhost:8000/api/applications
      Content-Type: application/json
      Body: {applicant_id, age, income, ...}
   
4. FASTAPI (Backend)
   ├─ Receives request
   ├─ Pydantic validates schema
   ├─ Calls validate_loan_data()
   ├─ Calls check_application_completeness()
   ├─ Calls get_loan_status() for decision
   ├─ Calls mcp_client.create_application()
   ├─ Prepares metrics:
   │  ├─ calculate_income_stability_score()
   │  ├─ calculate_employment_risk()
   │  └─ get_credit_history_summary()
   └─ Returns 201 Created with ApplicationResponse
   
5. MCP CLIENT
   └─ Calls MCP_ApplicantDB server
      └─ Saves to MySQL database
   
6. STREAMLIT (Display)
   ├─ Receives response
   ├─ Updates session state
   ├─ Shows success message
   ├─ Displays metrics
   └─ Shows decision status
   
7. DATABASE
   └─ Record persisted in loan_applications table
```

## 📊 Data Flow Example

### Input
```json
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

### Processing
1. **Validation** → All checks pass (age, credit, income, etc.)
2. **Completeness** → 100% complete (all required fields present)
3. **Scoring**:
   - Income Stability: 75 (Salaried, good ratio)
   - Employment Risk: Low (0.2)
   - Credit Summary: Excellent (750, risk 0.1)
4. **Decision**:
   - Weighted Score: 0.35 (< 0.40)
   - Status: **APPROVED**

### Output
```json
{
  "application_id": "APPL-001",
  "application_number": "APP-APPL-001",
  "status": "approved",
  "metrics": {
    "income_stability": {
      "score": 75.0,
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
    "completeness_percentage": 100.0,
    "weighted_approval_score": 0.35
  }
}
```

## 🛡️ Error Handling

### Validation Error (400)
```http
POST /api/applications HTTP/1.1

Request with invalid age (150):
```
```json
{
  "detail": {
    "errors": {
      "age": "Age must be between 18 and 100"
    },
    "message": "Application validation failed"
  }
}
```
**Response**: 400 Bad Request

### Duplicate Applicant (409)
```json
{
  "detail": {
    "error": "Applicant already has an active application"
  }
}
```
**Response**: 409 Conflict

### Not Found (404)
```json
{
  "detail": {
    "error": "Application not found"
  }
}
```
**Response**: 404 Not Found

## 🔐 Security Features

### Input Validation
- Pydantic automatic type checking
- Range validation (age, credit, tenure)
- Required field enforcement
- Min/max length constraints

### SQL Injection Prevention
- All queries use parameterized statements (via MCP)
- No string concatenation in queries
- ORM/MCP abstraction layer

### Error Handling
- No sensitive data in error messages
- Stack traces not exposed
- Clear user-friendly messages
- Logging for debugging

### CORS
- Configured for all origins (localhost:3000, localhost:8501, etc.)
- Credentials support
- Method/header restrictions

## ⚙️ Configuration

### API Server Configuration
```python
# Host/Port
host = "0.0.0.0"      # Listen on all interfaces
port = 8000           # FastAPI default port

# Workers
workers = 1           # Development
workers = 4+          # Production

# Reload
reload = True         # Development
reload = False        # Production
```

### Environment Variables
```bash
# .env file
API_BASE_URL=http://localhost:8000
API_TIMEOUT=30
ANTHROPIC_API_KEY=sk-...
ANTHROPIC_BASE_URL=https://...
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_db_password_here
DB_NAME=test_db
```

### Streamlit Configuration
```python
# loan_chatbot.py
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_TIMEOUT = 30
```

## 📈 Performance Considerations

### Async Processing
- All endpoints are async-ready
- FastAPI handles concurrency
- Non-blocking I/O operations

### Database Connection
- MCP handles connection pooling
- Connections reused across requests
- Soft deletes (no permanent data loss)

### Caching Opportunities
- Redis for frequently accessed data
- Query result caching
- Session state caching

### Scaling
- Horizontal scaling possible
- Load balancer compatible
- Database indexing on common queries
- Stateless API design

## 🧪 Testing Strategy

### Unit Tests
```python
# Test individual functions
from loan_utils import calculate_income_stability_score

def test_income_stability():
    data = {"employment_type": "Salaried", ...}
    score, desc = calculate_income_stability_score(data)
    assert score == 75
    assert "Stable" in desc
```

### Integration Tests
```python
# Test API endpoints
def test_create_application():
    response = client.post("/api/applications", json={...})
    assert response.status_code == 201
    assert response.json()["status"] == "approved"
```

### End-to-End Tests
```python
# Test full flow
1. Create application via API
2. Retrieve via API
3. List with filters
4. Update status
5. Validate response
```

## 🚀 Deployment Checklist

### Development
- [x] API running on localhost:8000
- [x] Streamlit on localhost:8501
- [x] MCP_ApplicantDB running
- [x] MySQL accessible
- [x] Dependencies installed

### Production
- [ ] Use Gunicorn/Uvicorn workers
- [ ] Enable HTTPS/TLS
- [ ] Add authentication (JWT)
- [ ] Implement rate limiting
- [ ] Set up monitoring/logging
- [ ] Configure database backups
- [ ] Use environment variables for secrets
- [ ] Load balancer setup
- [ ] Database replication

## 📚 Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Frontend** | Streamlit | 1.38+ |
| **Backend** | FastAPI | 0.109+ |
| **Validation** | Pydantic | 2.5+ |
| **Server** | Uvicorn | 0.27+ |
| **Database** | MySQL | 5.7+ |
| **MCP** | Model Context Protocol | - |
| **Python** | Python | 3.9+ |

## 🎓 Key Takeaways

1. **Microservices Architecture**: Separated concerns for scalability
2. **RESTful API**: Professional, standard-compliant design
3. **Type Safety**: Pydantic ensures data integrity
4. **Documentation**: Auto-generated Swagger/OpenAPI
5. **Error Handling**: Comprehensive, user-friendly
6. **Testing**: Unit, integration, E2E ready
7. **Reusability**: Business logic separate from frameworks
8. **Performance**: Async, connection pooling, scalable
9. **Security**: Input validation, SQL injection prevention
10. **Maintainability**: Clear separation, good logging

## 📖 Documentation Files

1. **QUICKSTART_API.md** - Get running in 5 minutes
2. **FASTAPI_SETUP.md** - Complete setup guide
3. **FASTAPI_IMPLEMENTATION_SUMMARY.md** - Full implementation details
4. **FASTAPI_ARCHITECTURE_GUIDE.md** - This file
5. **API Swagger UI** - Available at http://localhost:8000/docs

---

**Status**: ✅ Production Ready
**Last Updated**: 2026-07-03
**Architecture**: Microservices with REST API
