# Decision Synthesis MCP Server Setup Guide

## Installation

### 1. Install Dependencies
```bash
cd /home/ubuntu/Desktop/demo
npm install -g tsx
npm install
```

### 2. Create Database Table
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

### 3. Optional: Create Audit Trail Table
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

### 4. Environment Variables
Create `.env` with database credentials:
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_db_password_here
DB_NAME=test_db
```

## Running the Server

```bash
# Development mode
tsx decision-synthesis-mcp.ts

# Or build and run
npm run build
node decision-synthesis-mcp.js
```

Expected output:
```
Decision Synthesis MCP initialized and ready
Decision Synthesis MCP server connected
```

## Integration with Claude Code

Update `.claude/settings.json`:

```json
{
  "mcpServers": {
    "decision-synthesis": {
      "command": "tsx",
      "args": ["/home/ubuntu/Desktop/demo/decision-synthesis-mcp.ts"],
      "env": {
        "DB_HOST": "localhost",
        "DB_PORT": "3306",
        "DB_USER": "root",
        "DB_PASSWORD": "your_db_password_here",
        "DB_NAME": "test_db"
      }
    }
  }
}
```

## Available Tools

### 1. get_decision_thresholds
Get all decision threshold configurations and scoring weights

**Usage:**
```
get_decision_thresholds()
```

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
  "dti_thresholds": {
    "low_max": 0.36,
    "medium_max": 0.50,
    "high_max": 0.70
  },
  "credit_score_thresholds": {
    "excellent": 750,
    "good": 700,
    "fair": 650,
    "poor": 600,
    "very_poor": 0
  },
  "scoring_weights": {
    "dti_risk_weight": 0.30,
    "credit_risk_weight": 0.35,
    "loan_risk_weight": 0.25,
    "income_stability_weight": 0.10
  }
}
```

### 2. get_loan_policies
Get applicable loan policies and decision criteria

**Usage:**
```
get_loan_policies()
```

**Response:**
```json
{
  "effective_date": "2026-07-03T00:00:00Z",
  "policies": [
    {
      "policy_id": "POL-001",
      "name": "Primary Approval Policy",
      "description": "Main policy for loan approvals",
      "conditions": {
        "approval_score": "< 0.40",
        "confidence_level": "> 75%",
        "anomalies": "No critical anomalies"
      }
    },
    {
      "policy_id": "POL-002",
      "name": "Rejection Policy",
      "description": "Policy for loan rejections",
      "conditions": {
        "approval_score": ">= 0.65",
        "confidence_level": "> 60%",
        "risk_level": "Very High"
      }
    },
    ...
  ],
  "appeal_process": {
    "allowed": true,
    "max_appeals": 2,
    "review_period_days": 30
  }
}
```

### 3. get_historical_decisions
Query historical decision patterns

**Parameters:**
- `classification` (optional): Approve/Reject/Review
- `date_from` (optional): Start date (ISO format)
- `date_to` (optional): End date (ISO format)
- `min_confidence` (optional): Minimum confidence (0-100)
- `max_confidence` (optional): Maximum confidence (0-100)
- `limit` (optional): Number of records (1-1000, default 100)
- `offset` (optional): Pagination offset (default 0)

**Usage:**
```
get_historical_decisions(
  classification: "Approve",
  limit: 50
)
```

**Response:**
```json
{
  "records": [
    {
      "id": 1,
      "application_id": "APPL-001",
      "classification": "Approve",
      "risk_score": 22.0,
      "confidence_level": 85.0,
      "decision_timestamp": "2026-07-03T10:30:00Z",
      ...
    }
  ],
  "statistics": {
    "total_analyzed": 50,
    "approval_rate": "60.00%",
    "rejection_rate": "20.00%",
    "review_rate": "20.00%",
    "avg_confidence": "78.5",
    "avg_risk_score": "45.2",
    "distribution": {
      "approved": 30,
      "rejected": 10,
      "review": 10
    }
  }
}
```

### 4. store_loan_decision
Store decision in database with audit trail

**Parameters:**
- `application_id` (required): Unique identifier
- `classification` (required): Approve/Reject/Review
- `risk_score` (required): 0-100
- `confidence_level` (required): 0-100
- `key_factors` (required): JSON string of factors
- `explanation` (required): Natural language explanation
- `decision_rationale` (required): JSON string of rationale
- `approval_score` (optional): 0-1

**Usage:**
```
store_loan_decision(
  application_id: "APPL-001",
  classification: "Approve",
  risk_score: 22.0,
  confidence_level: 85.0,
  key_factors: "[{\"rank\": 1, \"type\": \"credit_profile\", ...}]",
  explanation: "APPROVE Decision on Application APPL-001: ...",
  decision_rationale: "{\"dti_risk\": 0.2, \"credit_risk\": 0.1, ...}",
  approval_score: 0.165
)
```

**Response:**
```json
{
  "success": true,
  "message": "Decision stored successfully",
  "application_id": "APPL-001"
}
```

### 5. get_loan_decision
Retrieve stored loan decision

**Parameters:**
- `application_id` (required): Application to retrieve

**Usage:**
```
get_loan_decision(application_id: "APPL-001")
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "application_id": "APPL-001",
    "classification": "Approve",
    "risk_score": 22.0,
    "confidence_level": 85.0,
    "approval_score": 0.165,
    "key_factors": [...],
    "explanation": "...",
    "decision_rationale": {...},
    "decision_timestamp": "2026-07-03T10:30:00Z",
    "created_at": "2026-07-03T10:30:00Z",
    "updated_timestamp": "2026-07-03T10:30:00Z"
  }
}
```

### 6. audit_decision
Get full audit trail for a decision

**Parameters:**
- `application_id` (required): Application to audit

**Usage:**
```
audit_decision(application_id: "APPL-001")
```

**Response:**
```json
{
  "success": true,
  "data": {
    "application_id": "APPL-001",
    "current_decision": {
      "classification": "Approve",
      "risk_score": 22.0,
      "confidence_level": 85.0,
      "decision_timestamp": "2026-07-03T10:30:00Z"
    },
    "audit_trail": [
      {
        "timestamp": "2026-07-03T10:30:00Z",
        "action": "decision_created",
        "actor": "system",
        "notes": null
      }
    ],
    "revision_count": 1
  }
}
```

## Testing with Claude

Once running, test with Claude:

```
> Store a decision for application APPL-001 with approval classification

Claude can then:
1. Call get_decision_thresholds() to validate thresholds
2. Call get_loan_policies() to review policies
3. Call store_loan_decision() to persist the decision
4. Call get_loan_decision() to verify storage
5. Call audit_decision() to view audit trail
```

## Troubleshooting

### "Connection refused"
```
Error: Cannot connect to database
Solution: Verify MySQL is running
mysql -u root -p -e "SELECT 1"
```

### "Unknown database"
```
Solution: Create database first
mysql -u root -p -e "CREATE DATABASE test_db"
```

### "Table doesn't exist"
```
Solution: Run CREATE TABLE statement above
mysql -u root -p test_db < schema.sql
```

### "Port already in use"
MCP doesn't expose ports—it uses stdio. If you see connection errors, ensure the environment variables are correct.

## Performance Tips

1. **Indexing:** Table has indexes on application_id, classification, timestamp
2. **Query Limits:** Default limit is 100 records, max is 1000
3. **Caching:** Consider caching thresholds since they rarely change
4. **Batch Operations:** Store multiple decisions efficiently

## Database Queries

### Get all approved applications
```sql
SELECT * FROM loan_decisions 
WHERE classification = "Approve"
ORDER BY decision_timestamp DESC;
```

### Get approval rate by date
```sql
SELECT DATE(decision_timestamp) as date,
       classification,
       COUNT(*) as count,
       ROUND(COUNT(*)/SUM(COUNT(*)) OVER (PARTITION BY DATE(decision_timestamp))*100, 2) as percentage
FROM loan_decisions
GROUP BY DATE(decision_timestamp), classification
ORDER BY date DESC;
```

### Get high-confidence decisions
```sql
SELECT application_id, classification, confidence_level, risk_score
FROM loan_decisions
WHERE confidence_level > 80
ORDER BY decision_timestamp DESC;
```

### Get decisions requiring review
```sql
SELECT application_id, classification, confidence_level, risk_score, explanation
FROM loan_decisions
WHERE classification = "Review"
ORDER BY decision_timestamp DESC;
```

## Security

✅ Implemented:
- Parameterized queries (SQL injection prevention)
- Credentials in environment variables
- Connection pooling with limits
- Proper error handling

⚠️ Consider adding:
- API authentication (JWT tokens)
- Rate limiting
- Encryption for sensitive data
- Audit logging
- Access control

## Monitoring

View MCP server logs:
```bash
# Monitor in real-time
tail -f /tmp/decision-synthesis-mcp.log

# Or capture in file
tsx decision-synthesis-mcp.ts > /tmp/decision-synthesis-mcp.log 2>&1 &
```

Monitor database:
```bash
# Connection count
SHOW PROCESSLIST;

# Table size
SELECT table_name, ROUND((data_length+index_length)/1024/1024) as size_mb 
FROM information_schema.tables 
WHERE table_name="loan_decisions";

# Decision counts
SELECT classification, COUNT(*) as count
FROM loan_decisions
GROUP BY classification;
```

## Scaling Considerations

For production:
1. **Connection Pooling:** Configured in pool settings (10 connections)
2. **Read Replicas:** Can query from replica for analytics
3. **Partitioning:** Partition loan_decisions by month if > 1M rows
4. **Archiving:** Archive old decisions to separate table after 1 year
5. **Backup:** Regular backups of decision history

## Architecture

```
Claude Code
    ↓
Decision Synthesis MCP Server
    ├─ get_decision_thresholds()
    ├─ get_loan_policies()
    ├─ get_historical_decisions()
    ├─ store_loan_decision()
    ├─ get_loan_decision()
    └─ audit_decision()
    ↓
MySQL Database (test_db)
    ├─ loan_decisions table
    └─ decision_audit_trail table (optional)
```

## Integration Points

### With Bank Loan Agent (FastAPI)
```python
# After risk analysis completes
from decision_agent import perform_complete_decision

decision = perform_complete_decision(application_data, risk_analysis)
# MCP tool: store_loan_decision() persists to database
```

### With Streamlit Frontend
```python
# Display decision on Status tab
st.metric("Classification", decision["classification"])
st.metric("Confidence", f"{decision['confidence_level']:.0f}%")
st.write("Explanation:", decision["explanation"])
```

### With Claude
```
Claude can query historical decisions:
Call get_historical_decisions() to find similar past applications
Call audit_decision() to review decision history
```

---

**Status**: ✅ Ready for Production
**Database**: MySQL (test_db)
**Tables**: loan_decisions + decision_audit_trail (optional)
**Tools**: 6 available
**Security**: Parameterized queries, connection pooling
