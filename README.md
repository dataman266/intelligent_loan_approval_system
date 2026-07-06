# Intelligent Loan Approval System - Enterprise-Grade Multi-Agent System

A production-ready, enterprise-grade loan processing system featuring a multi-agent architecture orchestrated through FastAPI and Streamlit.

## 📁 Project Structure

```
intelligent-loan-approval-system/
├── src/                           # Source code (Python packages)
│   ├── api/                       # FastAPI backend
│   │   └── app.py                # REST API endpoints
│   ├── agents/                    # Multi-agent system
│   │   ├── orchestrator.py        # Master orchestration engine
│   │   ├── risk/                  # Risk Analysis Agent
│   │   │   ├── risk_calculations.py
│   │   │   └── risk_schemas.py
│   │   ├── decision/              # Decision Agent
│   │   │   ├── decision_agent.py
│   │   │   ├── decision_calculations.py
│   │   │   └── decision_schemas.py
│   │   └── compliance/            # Compliance & Action Agent
│   │       ├── compliance_agent.py
│   │       ├── compliance_calculations.py
│   │       └── compliance_schemas.py
│   ├── ui/                        # Streamlit frontend
│   │   └── streamlit_app.py       # Web UI
│   ├── adapters/                  # External integrations
│   │   └── mcp_client.py          # MCP (Model Context Protocol) client
│   ├── core/                      # Core domain models
│   │   └── schemas.py             # Pydantic validation schemas
│   ├── utils/                     # Utility functions
│   │   └── loan_utils.py          # Loan processing utilities
│   └── config/                    # Configuration
│       └── settings.py            # Application settings
├── mcp-servers/                   # TypeScript MCP servers
│   ├── src/
│   │   ├── database/              # Database MCP servers
│   │   │   ├── mysql-mcp.ts
│   │   │   └── applicant-db-mcp.ts
│   │   └── services/              # Service MCP servers
│   │       ├── risk-rules-db-mcp.ts
│   │       ├── decision-synthesis-mcp.ts
│   │       └── notification-system-mcp.ts
│   ├── package.json
│   └── tsconfig.json
├── tests/                         # Test suites
│   ├── unit/                      # Unit tests
│   │   ├── test_orchestrator.py
│   │   └── test_utils.py
│   ├── integration/               # Integration tests
│   │   └── test_api.py
│   └── e2e/                       # End-to-end tests
│       └── test_workflow.py
├── db/                            # Database layer
│   └── migrations/                # SQL migrations
│       ├── 001_create_tables.sql
│       └── 002_seed_data.sql
├── docs/                          # Documentation
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── guides/
│   └── ...
├── config/                        # Configuration files
│   ├── .env.example
│   └── environments/
├── requirements/                  # Dependency management
│   └── base.txt
├── run_api.sh                     # Start API server
├── run_ui.sh                      # Start Streamlit UI
├── pyproject.toml                 # Python project config
└── README.md                      # This file
```

## 🎯 Architecture

### Multi-Agent Workflow (7 Steps)

1. **User Input** → Streamlit chatbot UI
2. **Data Forwarding** → FastAPI microservice receives application
3. **Orchestration** → Orchestration engine initiated
4. **Agent Invocation** → Risk, Decision, and Compliance agents called
5. **Analysis** → Each agent performs specialized analysis
6. **Synthesis** → Results aggregated and LLM invoked
7. **Decision Propagation** → Final decision returned to UI

### Core Components

#### 1. **Orchestration Engine** (`src/agents/orchestrator.py`)
Master coordinator that chains all three agents sequentially:
- Invokes Risk Analysis Agent
- Passes results to Decision Agent
- Passes decision to Compliance Agent
- Aggregates all results
- Returns complete workflow output

#### 2. **Risk Analysis Agent** (`src/agents/risk/`)
Analyzes financial and behavioral risk factors:
- Debt-to-Income (DTI) ratio calculation
- Credit score assessment
- Employment stability analysis
- Loan-to-income risk evaluation
- Returns: risk_score (0-100), risk levels, factors

#### 3. **Decision Agent** (`src/agents/decision/`)
Synthesizes lending decision based on analysis:
- Classification (Approve/Reject/Review)
- Approval score (0-1)
- Confidence level (0-100%)
- Key decision factors
- Explanation narrative
- Returns: LoanDecisionResult with all 5 components

#### 4. **Compliance Agent** (`src/agents/compliance/`)
Manages compliance workflows and actions:
- Applies compliance rules
- Determines action needed
- Identifies required verifications
- Generates case workflow
- Creates notifications
- Returns: ComplianceAnalysis with action suggestions

#### 5. **FastAPI Backend** (`src/api/app.py`)
REST API serving the application:
- `POST /api/applications` - Create and process loan application
- `GET /api/applications/{id}/orchestration` - Retrieve orchestration details
- `GET /health` - Health check endpoint

#### 6. **Streamlit UI** (`src/ui/streamlit_app.py`)
Web-based chatbot interface:
- Accept user input
- Display application results
- Show decision rationale
- Visualize agent analysis

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+ (for MCP servers)
- MySQL/MariaDB (for database)

### Installation

```bash
# Clone repository and navigate to project
cd bank-loan-agent

# Install Python dependencies
pip install -r requirements/base.txt

# Install MCP server dependencies
cd mcp-servers && npm install && cd ..
```

### Running the System

**Terminal 1 - API Server:**
```bash
./run_api.sh
# or: python -m uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Streamlit UI:**
```bash
./run_ui.sh
# or: streamlit run src/ui/streamlit_app.py
```

**Terminal 3 - MCP Servers (Optional):**
```bash
cd mcp-servers
npm run build
npm start
```

### Testing

**Run All Tests:**
```bash
python tests/e2e/test_workflow.py
```

**Run Unit Tests:**
```bash
pytest tests/unit/
```

**Run Integration Tests:**
```bash
pytest tests/integration/
```

## 📊 Data Flow

### Complete Workflow

```
User Input (Streamlit)
    ↓
POST /api/applications (FastAPI)
    ↓
execute_complete_loan_workflow() (Orchestrator)
    ├─ PHASE 1: perform_complete_risk_analysis()
    │  └─ Returns: risk_score, dti_risk, credit_risk, factors
    │
    ├─ PHASE 2: perform_complete_decision()
    │  └─ Returns: classification, approval_score, confidence_level
    │
    ├─ PHASE 3: perform_complete_compliance_workflow()
    │  └─ Returns: action_suggestion, verifications, workflow
    │
    └─ PHASE 4: Aggregate & Synthesize
       └─ Returns: Complete orchestrated result
    ↓
Response with Full Analysis (FastAPI)
    ↓
Display Results (Streamlit)
```

## 🧪 Test Results

**End-to-End Test Summary:**
- ✅ Happy Path (Low Risk): PASS
- ✅ Medium Risk Application: PASS
- ✅ High Risk Application: PASS
- ✅ Orchestration Details Retrieval: PASS
- ✅ Component Validation: PASS
- **Overall: 5/5 tests PASSED (100%)**

## 📝 Configuration

### Environment Variables (`.env`)
```
ANTHROPIC_API_KEY=your-key-here
API_BASE_URL=http://localhost:8000
API_TIMEOUT=30
DATABASE_URL=mysql://user:password@localhost:3306/loans
```

## 🔧 API Reference

### Create Application
```bash
curl -X POST http://localhost:8000/api/applications \
  -H "Content-Type: application/json" \
  -d {
    "applicant_id": "APP-001",
    "age": 35,
    "income": 120000,
    "employment_type": "Full-time",
    "credit_score": 750,
    "loan_amount": 300000,
    "tenure_months": 360,
    "existing_liabilities": 50000,
    "location": "New York"
  }
```

### Response
```json
{
  "success": true,
  "application_id": "APP-001",
  "status": "approved",
  "approval_probability": 0.85,
  "approval_reason": "...",
  "risk_analysis": {...},
  "decision": {...},
  "compliance": {...},
  "key_metrics": {...}
}
```

## 🏆 Key Features

✅ **Enterprise Architecture** - Domain-driven design with clear separation of concerns
✅ **Multi-Agent System** - Specialized agents for risk, decision, and compliance
✅ **Orchestration** - Master coordinator for sequential agent execution
✅ **Type Safety** - Pydantic schemas for all data models
✅ **Comprehensive Testing** - Unit, integration, and end-to-end test suites
✅ **REST API** - FastAPI-based backend with automatic documentation
✅ **Web UI** - Streamlit-based chatbot interface
✅ **Scalable** - Designed for growth and extensibility
✅ **MCP Integration** - Model Context Protocol servers for external tools

## 📚 Documentation

See `/docs` folder for detailed documentation:
- `ARCHITECTURE.md` - System architecture and design patterns
- `API.md` - REST API documentation
- `guides/` - Feature guides and tutorials

## 🤝 Contributing

Project follows enterprise best practices:
- Clear separation of concerns
- Type-safe Python with Pydantic
- Comprehensive test coverage
- Clean import paths with hierarchical structure

## 📄 License

All rights reserved.

---

**Status**: ✅ Production Ready
**Last Updated**: July 4, 2026
**Version**: 1.0.0
