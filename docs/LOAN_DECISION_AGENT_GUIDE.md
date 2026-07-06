# Loan Decision Agent - Complete Implementation Guide

## 🎯 Overview

The Loan Decision Agent synthesizes all assessment data (application info, risk analysis) to make final loan decisions. It provides:

1. **Classification** - Approve / Reject / Review
2. **Risk Score** - Comprehensive risk assessment (0-100)
3. **Confidence Level** - Decision confidence (0-100%)
4. **Key Decision Factors** - Top 3-5 factors driving decision
5. **Explanation** - Clear narrative explaining the decision

Supported by **DecisionSynthesis** MCP server providing decision rules, policies, historical patterns, and audit trails.

## 📦 Components

### 1. Decision Calculation Functions (decision_calculations.py)

**Core Functions:**

#### `calculate_approval_score(dti_risk, credit_risk, loan_risk, income_stability)`
Returns approval score (0-1, where 0 is safest)

```python
# Weighted combination of risk factors
approval_score = (
    dti_risk * 0.30 +
    credit_risk * 0.35 +
    loan_risk * 0.25 +
    (1.0 - income_stability) * 0.10
)
```

#### `calculate_confidence_score(approval_score, anomalies, completeness, income_stability, credit_risk)`
Returns confidence percentage (0-100)

**Confidence Modifiers:**
- +10%: 100% complete application
- -20%: Critical anomalies (each)
- -10%: High-risk anomalies (each)
- +10%: No anomalies detected
- -10%: Low income stability
- -15%: Poor credit profile

#### `extract_key_factors(application_data, risk_analysis)`
Returns list of top 3-5 factors ranked by importance

**Factor Types:**
1. Credit Profile (Excellent/Good/Fair/Poor)
2. Debt-to-Income Ratio (Health assessment)
3. Loan Amount Assessment (Relative to income)
4. Income Stability (Employment type impact)
5. Anomalies Detection (Issues found)

#### `classify_decision(approval_score, confidence_level, policies)`
Returns: (classification: str, reason: str)

**Classification Logic:**
```
Approve: score < 0.40 AND confidence > 75%
Reject: score >= 0.65 AND confidence > 60%
Review: 0.40 <= score < 0.65 OR confidence < 60%
```

#### `generate_decision_narrative(classification, key_factors, approval_score, risk_analysis, application_data)`
Returns natural language explanation of decision

#### `perform_loan_decision_analysis(application_data, risk_analysis, policies)`
Master function performing complete analysis and returning result dict

### 2. Decision Agent Orchestrator (decision_agent.py)

**Main Functions:**

#### `synthesize_decision(application_data, risk_analysis, policies)`
Main entry point: synthesizes all assessment data into final decision

**Returns:** LoanDecisionResult with all 5 components

#### `classify_loan(metrics, policies)`
Classifies loan as Approve/Reject/Review

#### `calculate_confidence_level(metrics, decision)`
Calculates confidence for given decision

#### `identify_key_factors(application_data, risk_analysis)`
Extracts top 3-5 decision factors

#### `generate_decision_explanation(decision_data)`
Generates narrative explanation

#### `perform_complete_decision(application_data, risk_analysis, policies)`
Master orchestration function executing complete decision process

### 3. Pydantic Schemas (decision_schemas.py)

Type-safe validation models:
- `DecisionFactor` - Individual factor details
- `DecisionMetrics` - All metrics
- `DecisionRationale` - Decision reasoning
- `LoanDecisionResult` - Complete result
- `DecisionThreshold` - Threshold configuration
- `PolicyRule` - Policy rule definition
- `PolicyRules` - All policy rules
- `LoanDecisionRecord` - Database record
- `DecisionStatistics` - Historical statistics
- `DecisionAuditTrail` - Audit trail data

### 4. DecisionSynthesis MCP Server (decision-synthesis-mcp.ts)

**6 MCP Tools:**

#### Tool 1: get_decision_thresholds()
Returns all decision threshold configurations

**Response:**
```json
{
  "approval_score": {
    "approve_threshold": 0.40,
    "reject_threshold": 0.65,
    "review_range_min": 0.40,
    "review_range_max": 0.65
  },
  "confidence": {
    "min_confidence_approve": 75,
    "min_confidence_reject": 60,
    "min_confidence_review": 50
  },
  "dti_thresholds": {...},
  "credit_score_thresholds": {...},
  "scoring_weights": {...}
}
```

#### Tool 2: get_loan_policies()
Returns applicable loan policies and decision criteria

**Response:**
```json
{
  "effective_date": "2026-07-03T00:00:00Z",
  "policies": [
    {
      "policy_id": "POL-001",
      "name": "Primary Approval Policy",
      "conditions": {
        "approval_score": "< 0.40",
        "confidence_level": "> 75%",
        "anomalies": "No critical anomalies"
      }
    },
    ...
  ]
}
```

#### Tool 3: get_historical_decisions(filters)
Query historical decision patterns

**Parameters:**
- classification: Approve/Reject/Review
- date_from, date_to: Date range
- min_confidence, max_confidence: Confidence range
- limit, offset: Pagination

**Returns:**
- records: List of historical decisions
- statistics: Approval rate, rejection rate, averages

#### Tool 4: store_loan_decision(params)
Store decision in database with audit trail

**Parameters:**
- application_id (required)
- classification (required): Approve/Reject/Review
- risk_score (required): 0-100
- confidence_level (required): 0-100
- key_factors (required): JSON string
- explanation (required): String
- decision_rationale (required): JSON string
- approval_score (optional): 0-1

**Returns:**
```json
{
  "success": true,
  "message": "Decision stored successfully",
  "application_id": "APPL-001"
}
```

#### Tool 5: get_loan_decision(application_id)
Retrieve stored decision

**Returns:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "application_id": "APPL-001",
    "classification": "Approve",
    "risk_score": 25.0,
    "confidence_level": 85.0,
    "key_factors": [...],
    "explanation": "...",
    "decision_timestamp": "2026-07-03T10:30:00Z"
  }
}
```

#### Tool 6: audit_decision(application_id)
Get full audit trail for decision

**Returns:**
```json
{
  "success": true,
  "data": {
    "application_id": "APPL-001",
    "current_decision": {...},
    "audit_trail": [...],
    "revision_count": 1
  }
}
```

## 🗄️ Database Schema

### loan_decisions Table
```sql
CREATE TABLE IF NOT EXISTS loan_decisions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  application_id VARCHAR(50) UNIQUE NOT NULL,
  classification VARCHAR(20) NOT NULL,
  risk_score FLOAT,
  confidence_level FLOAT,
  approval_score FLOAT,
  key_factors JSON,
  explanation TEXT,
  decision_rationale JSON,
  decision_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_application_id (application_id),
  INDEX idx_classification (classification),
  INDEX idx_timestamp (decision_timestamp)
);
```

### Optional: decision_audit_trail Table
```sql
CREATE TABLE IF NOT EXISTS decision_audit_trail (
  id INT AUTO_INCREMENT PRIMARY KEY,
  application_id VARCHAR(50) NOT NULL,
  action VARCHAR(100),
  actor VARCHAR(100),
  audit_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
  notes TEXT,
  change_details JSON,
  INDEX idx_application_id (application_id),
  INDEX idx_timestamp (audit_timestamp)
);
```

## 📊 Decision Workflow

### Example Analysis

**Input Application:**
```json
{
  "application_id": "APPL-001",
  "age": 35,
  "income": 75000,
  "employment_type": "Salaried",
  "credit_score": 750,
  "loan_amount": 300000,
  "tenure_months": 60,
  "existing_liabilities": 50000,
  "completeness_percentage": 100
}
```

**Input Risk Analysis:**
```json
{
  "dti_ratio": 8.0,
  "dti_risk_level": "Low",
  "credit_risk_level": "Excellent",
  "loan_amount_risk_level": "Low",
  "risk_score": 22.0,
  "overall_risk_level": "Low",
  "anomalies_detected": []
}
```

**Processing:**

1. **Convert risk levels to scores:**
   - DTI Risk: 0.2 (Low)
   - Credit Risk: 0.1 (Excellent)
   - Loan Risk: 0.2 (Low)
   - Income Stability: 0.8 (Salaried)

2. **Calculate approval score:**
   ```
   = (0.2 × 0.30) + (0.1 × 0.35) + (0.2 × 0.25) + (1.0 - 0.8) × 0.10
   = 0.06 + 0.035 + 0.05 + 0.02
   = 0.165
   ```

3. **Calculate confidence:**
   ```
   Base: 80%
   + 10% (100% complete)
   + 10% (no anomalies)
   + 5% (excellent credit)
   + 5% (stable income)
   = 110% → clamped to 100%
   ```

4. **Classify decision:**
   - Score 0.165 < 0.40 ✓
   - Confidence 100% > 75% ✓
   - **Classification: APPROVE**

5. **Extract key factors:**
   1. Excellent credit score (750+)
   2. Healthy DTI ratio (8.0%)
   3. Conservative loan amount (4x income)
   4. Stable salaried employment
   5. No anomalies detected

6. **Generate explanation:**
   ```
   APPROVE Decision on Application APPL-001:

   Primary Factors:
   • Excellent credit score (750)
   • Healthy DTI ratio (8.0% - Low)
   • Conservative loan amount (4.0x income)
   • Stable salaried employment
   • No anomalies detected

   Risk Assessment:
   • Debt-to-Income Ratio: 8.0% (Low)
   • Credit Score: 750 (Excellent)
   • Loan Amount Risk: Low

   Approval Score: 16.5/100

   Recommendation: Application recommended for approval with standard loan terms.
   ```

**Output LoanDecisionResult:**
```json
{
  "application_id": "APPL-001",
  "classification": "Approve",
  "classification_reason": "Low-risk profile with 100% confidence",
  "approval_score": 0.165,
  "risk_score": 22.0,
  "confidence_level": 100.0,
  "key_factors": [
    {
      "rank": 1,
      "type": "credit_profile",
      "description": "Excellent credit score",
      "value": 750,
      "impact": "Positive",
      "weight": 0.35
    },
    ...
  ],
  "explanation": "...",
  "decision_rationale": {
    "dti_risk": 0.2,
    "credit_risk": 0.1,
    "loan_risk": 0.2,
    "income_stability": 0.8,
    "anomaly_count": 0,
    "critical_anomalies": 0,
    "completeness_percentage": 100
  }
}
```

## 🚀 Usage Examples

### Using Decision Calculations

```python
from decision_agent import perform_complete_decision

application = {
    "application_id": "APPL-001",
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 300000,
    "tenure_months": 60,
    "existing_liabilities": 50000,
    "completeness_percentage": 100
}

risk_analysis = {
    "dti_ratio": 8.0,
    "dti_risk_level": "Low",
    "credit_risk_level": "Excellent",
    "loan_amount_risk_level": "Low",
    "risk_score": 22.0,
    "overall_risk_level": "Low",
    "anomalies_detected": []
}

result = perform_complete_decision(application, risk_analysis)

print(f"Decision: {result['classification']}")
print(f"Confidence: {result['confidence_level']:.0f}%")
print(f"Risk Score: {result['risk_score']:.0f}/100")
print(result['explanation'])
```

### Using with DecisionSynthesis MCP

Claude can call DecisionSynthesis tools:

```
Call get_decision_thresholds() → Get current policy configuration
Call get_loan_policies() → Review applicable policies
Call get_historical_decisions(classification="Approve") → Analyze approval patterns
Call store_loan_decision(...) → Persist decision with audit trail
Call get_loan_decision(application_id) → Retrieve stored decision
Call audit_decision(application_id) → Get full audit trail
```

## 📈 Decision Classification Details

### APPROVE Decision
**Conditions:**
- Approval score < 0.40 (low risk)
- Confidence > 75%
- No critical anomalies (or manageable)

**Indicators:**
- Strong credit profile (700+)
- Healthy DTI ratio (< 36%)
- Reasonable loan amount
- Stable employment

**Action:** Approve with standard loan terms

### REJECT Decision
**Conditions:**
- Approval score >= 0.65 (high risk)
- Confidence > 60%
- OR critical anomalies present

**Indicators:**
- Poor credit (< 600)
- Critical DTI (> 70%)
- Aggressive loan amount
- Unstable income

**Action:** Recommend rejection or require collateral/higher rates

### REVIEW Decision
**Conditions:**
- Approval score 0.40-0.65 (medium risk)
- OR confidence < 60%
- Conflicting indicators

**Indicators:**
- Mixed signals
- Moderate risk factors
- Uncertainty in data
- Policy requires manual review

**Action:** Requires manual underwriting review

## ✅ Verification Checklist

- [ ] decision_calculations.py functions work correctly
- [ ] decision_agent.py orchestration complete
- [ ] decision_schemas.py Pydantic models validate data
- [ ] decision-synthesis-mcp.ts MCP server starts successfully
- [ ] All 6 MCP tools functional
- [ ] loan_decisions table created in database
- [ ] Decisions stored correctly
- [ ] Confidence calculation produces 0-100%
- [ ] Classification logic works (Approve/Reject/Review)
- [ ] Key factors extracted and ranked (top 3-5)
- [ ] Risk scores integrated properly
- [ ] Explanations clear and accurate
- [ ] Historical patterns retrievable
- [ ] Audit trail complete
- [ ] .claude/settings.json updated with decision-synthesis

## 📚 Files Reference

| File | Purpose | Status |
|------|---------|--------|
| decision_calculations.py | Core decision logic | ✅ |
| decision_agent.py | Orchestration functions | ✅ |
| decision_schemas.py | Pydantic models | ✅ |
| decision-synthesis-mcp.ts | MCP server | ✅ |
| decision-synthesis-mcp-package.json | MCP config | ✅ |
| requirements_decision.txt | Dependencies | ✅ |
| LOAN_DECISION_AGENT_GUIDE.md | This guide | ✅ |
| DECISION_SYNTHESIS_MCP_SETUP.md | MCP setup | ✅ |

## 🔗 Integration with Existing System

**Data Flow:**
```
Loan Application
       ↓
Bank Loan Agent (FastAPI)
       ↓
Financial Risk Analysis
├─ DTI Calculation
├─ Credit Risk Assessment
├─ Loan Amount Analysis
├─ Anomaly Detection
└─ Risk Score (0-100)
       ↓
Loan Decision Agent
├─ Approval Score Synthesis
├─ Classification (Approve/Reject/Review)
├─ Confidence Level (0-100%)
├─ Key Factors Extraction
└─ Explanation Generation
       ↓
DecisionSynthesis MCP Server
├─ Store in Database
├─ Audit Trail
└─ Historical Analysis
       ↓
Streamlit Frontend
└─ Display Decision + Explanation
```

---

**Status**: ✅ Production Ready
**Components**: Decision Calculations + Agent + MCP Server
**Database**: MySQL (loan_decisions table)
**Integration**: Claude + Bank Loan Agent + Streamlit
