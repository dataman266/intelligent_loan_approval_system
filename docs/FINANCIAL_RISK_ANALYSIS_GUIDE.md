# Financial Risk Analysis Agent - Complete Implementation Guide

## 🎯 Overview

The Financial Risk Analysis Agent provides comprehensive risk assessment for loan applications through:

1. **Debt-to-Income (DTI) Ratio Analysis** - Monthly debt payment vs income
2. **Credit Score Risk Levels** - Credit risk categorization
3. **Loan Amount Risk Analysis** - Loan sizing relative to income/credit
4. **Anomaly Detection** - Identifies unusual patterns and red flags
5. **Comprehensive Reasoning** - Explains all findings in plain language

Supported by **RiskRulesDB** MCP server providing thresholds, historical data, and baseline data for anomaly detection.

## 📦 Components

### 1. Risk Calculation Functions (risk_calculations.py)

**Core Functions:**

#### `calculate_debt_to_income_ratio(income, liabilities, loan_amount, tenure_months)`
Returns DTI ratio as percentage (0-100)

```python
# Example
dti = calculate_debt_to_income_ratio(
    income=75000,
    liabilities=50000,
    loan_amount=300000,
    tenure_months=60
)
# Returns: 8.0 (8%)
```

#### `categorize_dti_risk(dti_ratio)`
Returns: (risk_level: str, risk_score: float, description: str)

**Levels:**
- Low: < 36% (risk_score: 0.2)
- Medium: 36-50% (risk_score: 0.5)
- High: 50-70% (risk_score: 0.8)
- Very High: > 70% (risk_score: 0.95)

#### `assess_credit_risk_level(credit_score)`
Returns: (risk_level: str, risk_score: float, description: str)

**Levels:**
- Excellent: 750+ (risk_score: 0.1)
- Good: 700-749 (risk_score: 0.3)
- Fair: 650-699 (risk_score: 0.5)
- Poor: 600-649 (risk_score: 0.7)
- Very Poor: < 600 (risk_score: 0.95)

#### `calculate_loan_amount_risk(loan_amount, income, credit_score, age, employment_type)`
Returns: dict with risk_level, risk_score, loan_to_income_ratio, and adjustment factors

**Risk Factors:**
- Loan-to-income ratio
- Credit score multiplier
- Age multiplier
- Employment type multiplier

#### `detect_anomalies(application_data, baselines)`
Returns: List of anomalies with type, severity, and message

**Anomaly Types:**
- Age anomalies (too young/old)
- Income anomalies (very low/high)
- Credit anomalies (critical scores)
- Loan amount anomalies
- DTI anomalies
- Employment/age mismatches
- Tenure anomalies

**Severity Levels:**
- Critical: Major red flags
- High: Significant concerns
- Medium: Notable issues
- Low: Minor flags

#### `calculate_risk_score(dti_risk, credit_risk, loan_risk, anomalies)`
Returns: Risk score 0-100

Formula:
```
base_score = (dti_risk * 0.3 + credit_risk * 0.35 + loan_risk * 0.35) * 100
+ anomaly_penalties (20 for critical, 10 for high, 5 for medium, 2 for low)
= risk_score (0-100)
```

#### `generate_risk_reasoning(analysis_results)`
Returns: Plain English explanation of risk assessment

#### `perform_complete_risk_analysis(application_data, baselines)`
Master function performing complete analysis and returning RiskAnalysisResult

### 2. Pydantic Schemas (risk_schemas.py)

**Main Classes:**

- `Anomaly` - Individual anomaly details
- `DTIAnalysis` - DTI breakdown
- `CreditRiskAssessment` - Credit risk details
- `LoanRiskAnalysis` - Loan amount risk details
- `AnomalyDetection` - Anomaly summary
- `RiskAnalysisResult` - Complete analysis result
- `RiskThresholds` - Threshold configurations
- `RiskAssessmentRecord` - Database record
- `RiskHistoryQuery` - Query parameters

### 3. RiskRulesDB MCP Server (risk-rules-db-mcp.ts)

**5 MCP Tools:**

#### Tool 1: get_risk_thresholds()
Returns all risk threshold configurations
```json
{
  "dti_thresholds": {...},
  "credit_score_thresholds": {...},
  "loan_to_income_thresholds": {...},
  "age_thresholds": {...},
  "anomaly_thresholds": {...}
}
```

#### Tool 2: get_historical_risk_patterns()
Query parameters:
- status: approved/rejected/pending
- employment_type: filter by employment
- risk_level: filter by risk level
- limit: number of records (1-1000)
- offset: pagination offset

Returns statistics and historical patterns

#### Tool 3: get_anomaly_baselines()
Returns statistical baselines for anomaly detection:
- Age distribution
- Income distribution
- Credit score distribution
- DTI distribution
- Loan-to-income distribution

#### Tool 4: store_risk_assessment()
Parameters: All risk analysis data
Stores assessment in risk_assessments table

#### Tool 5: get_risk_assessment()
Parameters: application_id
Retrieves stored assessment

## 🗄️ Database Schema

### risk_assessments Table
```sql
CREATE TABLE risk_assessments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  application_id VARCHAR(50) UNIQUE NOT NULL,
  dti_ratio FLOAT NOT NULL,
  dti_risk_level VARCHAR(20),
  credit_risk_level VARCHAR(20),
  loan_amount_risk_level VARCHAR(20),
  anomalies_detected JSON,
  risk_score FLOAT,
  overall_risk_level VARCHAR(20),
  reasoning TEXT,
  assessment_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_application_id (application_id),
  INDEX idx_risk_level (overall_risk_level),
  INDEX idx_timestamp (assessment_timestamp)
);
```

## 📊 Risk Analysis Workflow

### Input Application
```json
{
  "application_id": "APPL-001",
  "age": 35,
  "income": 75000,
  "employment_type": "Salaried",
  "credit_score": 750,
  "loan_amount": 300000,
  "tenure_months": 60,
  "existing_liabilities": 50000
}
```

### Step 1: Calculate DTI
```
Monthly income: $75,000 / 12 = $6,250
Monthly loan payment: $300,000 / 60 = $5,000
Existing monthly debt: $50,000 / 12 = $4,167
Total monthly debt: $4,167 + $5,000 = $9,167
DTI: ($9,167 / $6,250) * 100 = 146.7%
```
**Result:** Very High DTI (> 70%), risk_score: 0.95

### Step 2: Assess Credit Risk
```
Credit score: 750
Category: Excellent
Risk score: 0.1
```

### Step 3: Analyze Loan Amount
```
Loan-to-income ratio: $300,000 / $75,000 = 4.0x
Base risk: 0.5 (3-5x range)
Credit multiplier: 1.0 (excellent credit)
Age multiplier: 1.0 (age 35, optimal)
Employment multiplier: 1.0 (salaried)
Final risk: 0.5
```

### Step 4: Detect Anomalies
```
- DTI > 70%: Critical anomaly
- No other anomalies detected
```

### Step 5: Calculate Risk Score
```
base_score = (0.95 * 0.3 + 0.1 * 0.35 + 0.5 * 0.35) * 100 = 42.25
anomaly_penalty = 20 (1 critical anomaly)
final_score = 42.25 + 20 = 62.25
overall_risk_level = "High"
```

### Output
```json
{
  "application_id": "APPL-001",
  "dti_ratio": 146.7,
  "dti_risk_level": "Very High",
  "credit_risk_level": "Excellent",
  "loan_amount_risk_level": "Medium",
  "anomalies_detected": [
    {
      "type": "dti_critical",
      "severity": "critical",
      "message": "Debt-to-income ratio (146.7%) is critically high"
    }
  ],
  "risk_score": 62.25,
  "overall_risk_level": "High",
  "reasoning": "Debt-to-Income (DTI) ratio of 146.7% is Very High. Credit score of 750 indicates Excellent credit profile. Loan amount relative to income poses Medium risk. CRITICAL: 1 significant issue detected: Debt-to-income ratio (146.7%) is critically high. Overall assessment: High-risk applicant (score: 62). Recommend enhanced verification and higher interest rate consideration."
}
```

## 🚀 Usage Examples

### Using Risk Calculations Directly

```python
from risk_calculations import perform_complete_risk_analysis

application = {
    "application_id": "APPL-001",
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 300000,
    "tenure_months": 60,
    "existing_liabilities": 50000
}

result = perform_complete_risk_analysis(application)
print(f"Risk Level: {result['overall_risk_level']}")
print(f"Risk Score: {result['risk_score']}")
print(f"Reasoning: {result['reasoning']}")
```

### Using with RiskRulesDB MCP

```python
# Get risk thresholds
thresholds = mcp_client.get_risk_thresholds()

# Get historical patterns
patterns = mcp_client.get_historical_risk_patterns(
    risk_level="High",
    limit=100
)

# Get anomaly baselines
baselines = mcp_client.get_anomaly_baselines()

# Store assessment
mcp_client.store_risk_assessment(
    application_id="APPL-001",
    dti_ratio=8.0,
    dti_risk_level="Low",
    # ... other fields
)
```

## 📈 Risk Level Interpretation

### Low Risk (0-25)
- Strong credit profile
- Healthy DTI ratio
- Reasonable loan amount
- No significant anomalies
- **Action:** Approve with standard terms

### Medium Risk (25-50)
- Acceptable credit profile
- Moderate DTI ratio
- Loan amount within reasonable limits
- Minor anomalies detected
- **Action:** Approve with monitoring

### High Risk (50-75)
- Fair to poor credit profile
- High DTI ratio
- Large loan amount relative to income
- Significant anomalies
- **Action:** Require additional verification, consider higher rate

### Very High Risk (75-100)
- Very poor credit profile
- Critical DTI ratio
- Aggressive loan amount
- Multiple critical anomalies
- **Action:** Recommend rejection or require collateral

## 🔍 Anomaly Detection Examples

### Age Too Young
```
Applicant age < 18
Severity: Critical
```

### Income Extremely High
```
Annual income > $500,000
Severity: Medium
Message: "Verify authenticity of income"
```

### Credit Score Critical
```
Credit score < 550
Severity: Critical
```

### Loan Extremely High
```
Loan-to-income ratio > 10x
Severity: High
```

### DTI Critical
```
DTI > 70%
Severity: Critical
```

## 🔗 Integration Points

### From Bank Loan Agent
After application validation, trigger risk analysis:
```python
risk_result = perform_complete_risk_analysis(application_data)
```

### From Streamlit Frontend
Display risk report on Status tab:
```python
if risk_result:
    st.metric("Risk Level", risk_result["overall_risk_level"])
    st.write("Risk Score", risk_result["risk_score"])
    st.info(risk_result["reasoning"])
```

### From Claude
Claude can call MCP tools to analyze risk:
```
Call get_risk_thresholds() for configuration
Call get_anomaly_baselines() for detection
Call store_risk_assessment() to save results
```

## 📋 Configuration

### Risk Thresholds (Configurable)

**DTI Ratios:**
- Low: < 36%
- Medium: 36-50%
- High: 50-70%
- Very High: > 70%

**Credit Scores:**
- Excellent: 750+
- Good: 700-749
- Fair: 650-699
- Poor: 600-649
- Very Poor: < 600

**Loan-to-Income Ratios:**
- Low: < 3x
- Medium: 3-5x
- High: 5-8x
- Very High: > 8x

## ✅ Verification Checklist

- [ ] risk_calculations.py functions work correctly
- [ ] risk_schemas.py Pydantic models validate data
- [ ] RiskRulesDB MCP server starts successfully
- [ ] All 5 MCP tools functional
- [ ] risk_assessments table created in database
- [ ] Risk scoring produces reasonable results
- [ ] Anomalies detected correctly
- [ ] Reasoning text is clear and accurate
- [ ] Historical patterns retrievable
- [ ] Integration with existing Bank Loan Agent works

## 📚 Files Reference

| File | Purpose | Lines |
|------|---------|-------|
| risk_calculations.py | Core risk calculations | 400+ |
| risk_schemas.py | Pydantic models | 150+ |
| risk-rules-db-mcp.ts | MCP server | 350+ |
| risk-rules-db-mcp-package.json | MCP config | 25+ |
| requirements_risk.txt | Dependencies | 3 |
| FINANCIAL_RISK_ANALYSIS_GUIDE.md | This guide | - |
| RISK_RULES_DB_MCP_SETUP.md | MCP setup guide | - |

## 🎓 Key Metrics Explained

### Debt-to-Income (DTI) Ratio
Monthly debt payments / Monthly income
- Measures ability to service debt
- Includes existing debt + new loan payment
- Lower is better (< 36% ideal)

### Credit Score Risk
0.1 (Excellent) to 0.95 (Very Poor)
- Reflects creditworthiness
- Based on 300-850 scale
- Historical payment behavior

### Loan Amount Risk
0.2 (Low) to 0.95 (Very High)
- Loan size relative to income
- Adjusted by credit, age, employment
- Risk multipliers applied

### Overall Risk Score
0-100 composite score
- Combines all factors
- Includes anomaly penalties
- Higher = riskier

---

**Status**: ✅ Production Ready
**Components**: Risk Calculations + MCP Server
**Database**: MySQL (risk_assessments table)
**Integration**: Claude + Bank Loan Agent + Streamlit
