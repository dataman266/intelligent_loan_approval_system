# Loan Decision Agent - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Create Database Table
```sql
mysql -u root -p test_db << 'EOF'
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
EOF
```

### Step 2: Start MCP Server
```bash
cd /home/ubuntu/Desktop/demo
tsx decision-synthesis-mcp.ts
```

### Step 3: Use in Python
```python
from decision_agent import perform_complete_decision

# Application data from risk analysis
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

# Risk analysis result
risk_analysis = {
    "dti_ratio": 8.0,
    "dti_risk_level": "Low",
    "credit_risk_level": "Excellent",
    "loan_amount_risk_level": "Low",
    "risk_score": 22.0,
    "overall_risk_level": "Low",
    "anomalies_detected": []
}

# Get decision
result = perform_complete_decision(application, risk_analysis)

# Display results
print(f"Decision: {result['classification']}")
print(f"Confidence: {result['confidence_level']:.0f}%")
print(f"Risk Score: {result['risk_score']:.1f}/100")
print(f"\nExplanation:\n{result['explanation']}")

# Key factors
print("\nKey Decision Factors:")
for factor in result['key_factors']:
    print(f"  {factor['rank']}. {factor['description']} ({factor['impact']})")
```

### Step 4: Use with Claude
Ask Claude to make a decision:
```
Can you make a loan decision for application APPL-001?
Please use the DecisionSynthesis MCP server to:
1. Get decision thresholds
2. Store the decision
3. Retrieve and confirm it was stored
```

## 📊 What It Does

### Input
- Application data (age, income, employment, credit, loan amount)
- Risk analysis result (DTI, credit risk, loan risk, anomalies)

### Processing
1. Synthesize risk factors into approval score
2. Calculate confidence level
3. Extract top 3-5 decision factors
4. Classify as Approve/Reject/Review
5. Generate explanation

### Output
```
Classification: Approve / Reject / Review
Risk Score: 0-100
Confidence Level: 0-100%
Key Factors: Top 3-5 ranked factors
Explanation: Plain English narrative
```

## 📁 Files Created

| File | Size | Purpose |
|------|------|---------|
| decision_calculations.py | 15K | Core decision logic |
| decision_agent.py | 11K | Orchestration functions |
| decision_schemas.py | 6K | Data validation models |
| decision-synthesis-mcp.ts | 17K | MCP server |
| requirements_decision.txt | <1K | Dependencies |
| LOAN_DECISION_AGENT_GUIDE.md | 14K | Full documentation |
| DECISION_SYNTHESIS_MCP_SETUP.md | 12K | Server setup |
| LOAN_DECISION_AGENT_COMPLETE.md | 13K | Implementation details |

## 🔑 Key Concepts

### Decision Classification
- **Approve**: Low-risk profile with high confidence
- **Reject**: High-risk profile with sufficient confidence
- **Review**: Medium-risk or uncertain - requires manual review

### Approval Score (0-1, lower is better)
```
= dti_risk × 0.30
+ credit_risk × 0.35
+ loan_risk × 0.25
+ (1.0 - income_stability) × 0.10
```

### Confidence (0-100%)
- Base: 80%
- +10%: Complete application
- +10%: No anomalies
- -20%: Critical anomalies (each)
- -10%: High-risk anomalies (each)

### Key Decision Factors (Ranked 1-5)
1. Credit Profile
2. Debt-to-Income Ratio
3. Loan Amount Assessment
4. Income Stability
5. Anomalies Detected

## 🛠️ Core Functions

### `perform_complete_decision(application_data, risk_analysis, policies=None)`
**Master function** - executes complete decision process

```python
result = perform_complete_decision(application, risk_analysis)
# Returns dict with classification, risk_score, confidence_level, key_factors, explanation
```

### `synthesize_decision(application_data, risk_analysis, policies=None)`
**Main entry point** - returns LoanDecisionResult object

```python
from decision_schemas import LoanDecisionResult
result: LoanDecisionResult = synthesize_decision(application, risk_analysis)
```

### `classify_loan(metrics, policies=None)`
**Classification only** - returns (classification, reason)

```python
classification, reason = classify_loan(metrics)
# Returns ("Approve", "Low-risk profile with 100% confidence")
```

### `calculate_confidence_level(metrics, decision)`
**Confidence calculation** - returns 0-100

```python
confidence = calculate_confidence_level(metrics, "Approve")
# Returns 85.0
```

### `identify_key_factors(application_data, risk_analysis)`
**Factor extraction** - returns list of top factors

```python
factors = identify_key_factors(application, risk_analysis)
# Returns [{rank, type, description, value, impact, weight}, ...]
```

## 📊 Example Results

### Low-Risk Application
```
Classification: Approve
Risk Score: 22.0/100
Confidence: 100%
Key Factors:
  1. Excellent credit score (750) - Positive
  2. Healthy DTI ratio (8.0%) - Positive
  3. Conservative loan amount (4.0x) - Positive
  4. Stable salaried employment - Positive
  5. No anomalies detected - Positive
```

### Medium-Risk Application
```
Classification: Review
Risk Score: 48.0/100
Confidence: 65%
Key Factors:
  1. Fair credit score (680) - Neutral
  2. Moderate DTI ratio (42%) - Neutral
  3. Reasonable loan amount (5.2x) - Neutral
  4. Self-employed income - Negative
  5. 1 medium anomaly detected - Negative
```

### High-Risk Application
```
Classification: Reject
Risk Score: 78.0/100
Confidence: 72%
Key Factors:
  1. Poor credit score (580) - Negative
  2. Critical DTI ratio (68%) - Negative
  3. Large loan amount (7.5x) - Negative
  4. Unstable income - Negative
  5. 2 critical anomalies - Negative
```

## 🔌 MCP Server Tools

### Get Thresholds
```python
# Claude calls: get_decision_thresholds()
# Returns: All policy thresholds and weights
```

### Get Policies
```python
# Claude calls: get_loan_policies()
# Returns: All decision policies
```

### Query History
```python
# Claude calls: get_historical_decisions(classification="Approve", limit=50)
# Returns: Historical decisions + statistics
```

### Store Decision
```python
# Claude calls: store_loan_decision(
#   application_id="APPL-001",
#   classification="Approve",
#   risk_score=22.0,
#   confidence_level=100.0,
#   key_factors="[...]",
#   explanation="...",
#   decision_rationale="{...}"
# )
```

### Retrieve Decision
```python
# Claude calls: get_loan_decision(application_id="APPL-001")
# Returns: Stored decision details
```

### Audit Trail
```python
# Claude calls: audit_decision(application_id="APPL-001")
# Returns: Full decision history and changes
```

## ✅ Verification

Test that everything works:

```bash
# 1. Check syntax
python3 -m py_compile decision_calculations.py decision_agent.py decision_schemas.py

# 2. Test imports
python3 -c "from decision_agent import perform_complete_decision; print('✅ Imports work')"

# 3. Verify database table exists
mysql -u root -p test_db -e "DESCRIBE loan_decisions;"

# 4. Start server in background
tsx decision-synthesis-mcp.ts &

# 5. Test with sample data
python3 << 'EOF'
from decision_agent import perform_complete_decision

app = {
    "application_id": "TEST-001",
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 300000,
    "tenure_months": 60,
    "existing_liabilities": 50000,
    "completeness_percentage": 100
}

risk = {
    "dti_ratio": 8.0,
    "dti_risk_level": "Low",
    "credit_risk_level": "Excellent",
    "loan_amount_risk_level": "Low",
    "risk_score": 22.0,
    "overall_risk_level": "Low",
    "anomalies_detected": []
}

result = perform_complete_decision(app, risk)
print(f"✅ Classification: {result['classification']}")
print(f"✅ Confidence: {result['confidence_level']:.0f}%")
print(f"✅ Risk Score: {result['risk_score']:.1f}/100")
print(f"✅ Factors: {len(result['key_factors'])} extracted")
EOF
```

## 🚀 Next Steps

1. **Create table**: Run SQL from Step 1
2. **Start server**: Run MCP server in terminal
3. **Test locally**: Run Python examples
4. **Integrate**: Connect to Bank Loan Agent
5. **Deploy**: Use with Claude and Streamlit

## 📚 Documentation

- **LOAN_DECISION_AGENT_GUIDE.md** - Complete technical guide
- **DECISION_SYNTHESIS_MCP_SETUP.md** - MCP server setup
- **LOAN_DECISION_AGENT_COMPLETE.md** - Full implementation details

## 💡 Tips

1. **Always provide risk_analysis result** - Decision agent needs this input
2. **Check completeness_percentage** - Affects confidence level
3. **Review key_factors** - Shows what drove the decision
4. **Read explanation** - Natural language rationale
5. **Monitor confidence** - Low confidence suggests review needed

## 🔍 Debugging

### "Classification always Review"?
Check confidence level - may need to increase threshold or improve data quality

### "Risk score seems high"?
Look at anomalies_detected - critical anomalies add significant penalties

### "Confidence too low"?
Check completeness_percentage and anomaly_count in decision_rationale

### "Factors missing"?
Ensure application_data and risk_analysis have all required fields

---

**Status**: ✅ Ready to use
**Version**: 1.0 Complete
**Database**: MySQL (loan_decisions table)
**Integration**: Claude + Bank Loan Agent + Streamlit

🎉 **Start using the Loan Decision Agent now!**
