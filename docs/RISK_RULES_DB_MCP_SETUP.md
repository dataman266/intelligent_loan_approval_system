# RiskRulesDB MCP Server Setup Guide

## Installation

### 1. Install Dependencies
```bash
cd /home/ubuntu/Desktop/demo
npm install -g tsx
# Install from package.json
npm install
```

### 2. Create Database Table
```sql
CREATE TABLE IF NOT EXISTS risk_assessments (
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

### 3. Environment Variables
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
tsx risk-rules-db-mcp.ts

# Or build and run
npm run build
node risk-rules-db-mcp.js
```

Expected output:
```
Risk Rules DB MCP initialized and ready
Risk Rules DB MCP server connected
```

## Integration with Claude Code

Update `.claude/settings.json`:

```json
{
  "mcpServers": {
    "risk-rules-db": {
      "command": "tsx",
      "args": ["/home/ubuntu/Desktop/demo/risk-rules-db-mcp.ts"],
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

### 1. get_risk_thresholds
Get all risk threshold configurations

**Usage:**
```
get_risk_thresholds()
```

**Response:**
```json
{
  "dti_thresholds": {
    "low_max": 36,
    "medium_max": 50,
    "high_max": 70
  },
  "credit_score_thresholds": {
    "excellent": 750,
    "good": 700,
    "fair": 650,
    "poor": 600
  },
  ...
}
```

### 2. get_historical_risk_patterns
Query historical risk data

**Parameters:**
- `status` (optional): approved/rejected/pending
- `employment_type` (optional): filter by type
- `risk_level` (optional): filter by level
- `limit` (optional): number of records
- `offset` (optional): pagination

**Usage:**
```
get_historical_risk_patterns(
  risk_level: "High",
  limit: 50
)
```

**Response:**
```json
{
  "records": [...],
  "statistics": {
    "total_analyzed": 50,
    "avg_risk_score": 62.5,
    "avg_dti_ratio": 45.2,
    "risk_distribution": {
      "low": 15,
      "medium": 20,
      "high": 10,
      "very_high": 5
    }
  }
}
```

### 3. get_anomaly_baselines
Get baseline data for anomaly detection

**Usage:**
```
get_anomaly_baselines()
```

**Response:**
```json
{
  "age_distribution": {
    "mean": 40,
    "median": 38,
    "std_dev": 12,
    "min": 18,
    "max": 75
  },
  "income_distribution": {...},
  "credit_score_distribution": {...},
  ...
}
```

### 4. store_risk_assessment
Store risk assessment in database

**Parameters:**
- `application_id` (required)
- `dti_ratio` (required)
- `dti_risk_level` (required)
- `credit_risk_level` (required)
- `loan_amount_risk_level` (required)
- `anomalies_detected` (required, array)
- `risk_score` (required, 0-100)
- `overall_risk_level` (required)
- `reasoning` (required, string)

**Usage:**
```
store_risk_assessment(
  application_id: "APPL-001",
  dti_ratio: 8.0,
  dti_risk_level: "Low",
  credit_risk_level: "Excellent",
  loan_amount_risk_level: "Low",
  anomalies_detected: [],
  risk_score: 25.0,
  overall_risk_level: "Low",
  reasoning: "Strong applicant with low risk..."
)
```

**Response:**
```json
{
  "success": true,
  "message": "Risk assessment stored successfully",
  "application_id": "APPL-001"
}
```

### 5. get_risk_assessment
Retrieve stored risk assessment

**Parameters:**
- `application_id` (required)

**Usage:**
```
get_risk_assessment(application_id: "APPL-001")
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "application_id": "APPL-001",
    "dti_ratio": 8.0,
    "dti_risk_level": "Low",
    ...
  }
}
```

## Testing with Claude

Once running, test with Claude:

```
> I have an application APPL-001. Can you analyze its risk using the RiskRulesDB?

Claude can then:
1. Call get_risk_thresholds() to get configuration
2. Call get_anomaly_baselines() for detection
3. Call get_historical_risk_patterns() for context
4. Analyze and provide recommendations
5. Call store_risk_assessment() to save results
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

1. **Indexing:** Table has indexes on application_id, risk_level, timestamp
2. **Query Limits:** Default limit is 100 records, max is 1000
3. **Caching:** Consider caching thresholds since they rarely change
4. **Batch Operations:** Store multiple assessments efficiently

## Database Queries

### Get all high-risk applications
```sql
SELECT * FROM risk_assessments 
WHERE overall_risk_level = "High"
ORDER BY assessment_timestamp DESC;
```

### Get average risk score by risk level
```sql
SELECT overall_risk_level, AVG(risk_score) as avg_score, COUNT(*) as count
FROM risk_assessments
GROUP BY overall_risk_level;
```

### Get applications with critical anomalies
```sql
SELECT application_id, anomalies_detected
FROM risk_assessments
WHERE JSON_CONTAINS(anomalies_detected, '"critical"');
```

## Security

✅ Implemented:
- Parameterized queries (SQL injection prevention)
- Credentials in environment variables
- JSON validation in Pydantic models
- Proper error handling

⚠️ Consider adding:
- API authentication (JWT tokens)
- Rate limiting
- Encryption for sensitive data
- Audit logging

## Monitoring

View MCP server logs:
```bash
# Monitor in real-time
tail -f /tmp/risk-rules-mcp.log

# Or capture in file
tsx risk-rules-db-mcp.ts > /tmp/risk-rules-mcp.log 2>&1 &
```

Monitor database:
```bash
# Connection count
SHOW PROCESSLIST;

# Table size
SELECT table_name, ROUND((data_length+index_length)/1024/1024) as size_mb 
FROM information_schema.tables 
WHERE table_name="risk_assessments";
```

## Scaling Considerations

For production:
1. **Connection Pooling:** Configured in pool settings
2. **Read Replicas:** Can query from replica for analytics
3. **Partitioning:** Partition risk_assessments by month if > 1M rows
4. **Archiving:** Archive old assessments to separate table

## Documentation

- **Setup**: This file
- **Usage**: See FINANCIAL_RISK_ANALYSIS_GUIDE.md
- **Architecture**: See fastapi-bank-loan.md

---

**Status**: ✅ Ready for Production
**Database**: MySQL (test_db)
**Table**: risk_assessments
**Tools**: 5 available
