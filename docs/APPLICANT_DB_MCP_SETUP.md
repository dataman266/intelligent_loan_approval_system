# MCP_ApplicantDB Server Setup Guide

## Overview
MCP_ApplicantDB is a specialized Model Context Protocol server that provides a bridge between the Bank Loan Agent application and the MySQL database storing loan applications. It offers 5 high-level operations for managing loan applications.

## Installation

1. **Install dependencies:**
   ```bash
   npm install -g tsx
   npm install
   ```

2. **Set up environment variables:**
   ```bash
   export DB_HOST=localhost
   export DB_PORT=3306
   export DB_USER=root
   export DB_PASSWORD=your_db_password_here
   export DB_NAME=test_db
   ```

   Or add to `.env`:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_db_password_here
   DB_NAME=test_db
   ```

## Running the MCP Server

```bash
# Using tsx (recommended for development)
tsx applicant-db-mcp.ts

# Or build and run with Node
npm run build
node applicant-db-mcp.js
```

## Integration with Claude Code

Add to `.claude/settings.json`:

```json
{
  "mcpServers": {
    "applicant-db": {
      "command": "tsx",
      "args": ["/home/ubuntu/Desktop/demo/applicant-db-mcp.ts"],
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

### 1. create_application
**Create a new loan application in the database**

**Parameters:**
- `applicant_id` (string, required) - Unique applicant identifier
- `age` (number, required) - Applicant age
- `income` (number, required) - Annual income
- `employment_type` (string, required) - Type of employment (employed, self-employed, student, unemployed)
- `credit_score` (number, required) - Credit score (300-850)
- `loan_amount` (number, required) - Requested loan amount
- `tenure_months` (number, required) - Loan tenure in months (6-360)
- `existing_liabilities` (number, required) - Existing liabilities
- `location` (string, required) - Location (city/state)
- `status` (string, optional) - Status (pending/approved/rejected), defaults to "pending"
- `approval_probability` (number, optional) - Approval probability (0-1)
- `approval_reason` (string, optional) - Reason for decision

**Response:**
```json
{
  "success": true,
  "application_id": "APPL-001",
  "application_number": "APP-20260703111234",
  "message": "Application created successfully",
  "timestamp": "2026-07-03T11:12:34.000Z"
}
```

**Safety Features:**
- Prevents duplicate applicant_id (rejects if applicant already has active application)
- Auto-generates application_number with timestamp
- Sets application_timestamp to current time

### 2. get_application
**Retrieve a specific loan application**

**Parameters:**
- `application_id` (string, optional) - Application ID
- `applicant_id` (string, optional) - Applicant ID
- Either `application_id` OR `applicant_id` must be provided

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "application_id": "APPL-001",
    "application_number": "APP-20260703111234",
    "applicant_id": "APPL-001",
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 300000,
    "tenure_months": 60,
    "existing_liabilities": 50000,
    "location": "San Francisco, CA",
    "status": "approved",
    "approval_probability": 0.92,
    "approval_reason": "Strong credit score and stable income",
    "application_timestamp": "2026-07-03T10:30:00.000Z"
  }
}
```

### 3. list_applications
**List loan applications with optional filters**

**Parameters:**
- `status` (string, optional) - Filter by status (pending/approved/rejected)
- `employment_type` (string, optional) - Filter by employment type
- `location` (string, optional) - Filter by location
- `credit_score_min` (number, optional) - Minimum credit score
- `credit_score_max` (number, optional) - Maximum credit score
- `limit` (number, optional) - Records to return (default: 50, max: 1000)
- `offset` (number, optional) - Pagination offset (default: 0)

**Examples:**
```
list_applications()
→ Returns all applications (up to 50)

list_applications(status: "approved", limit: 10)
→ Returns up to 10 approved applications

list_applications(
  employment_type: "self-employed",
  credit_score_min: 700,
  limit: 25,
  offset: 50
)
→ Returns self-employed applicants with credit score >= 700, paginated
```

**Response:**
```json
{
  "success": true,
  "data": [
    {...application1},
    {...application2}
  ],
  "total_count": 42,
  "returned_count": 10,
  "limit": 10,
  "offset": 0
}
```

### 4. update_application
**Update loan application status or decision**

**Parameters:**
- `application_id` (string, required) - Application ID to update
- `status` (string, optional) - New status (pending/approved/rejected)
- `approval_probability` (number, optional) - Approval probability (0-1)
- `approval_reason` (string, optional) - Reason for decision

**Note:** Cannot update applicant information (immutable after creation). Only status and decision fields can be modified.

**Response:**
```json
{
  "success": true,
  "message": "Application updated successfully",
  "data": {...updated_application}
}
```

### 5. delete_application
**Soft delete a loan application**

**Parameters:**
- `application_id` (string, required) - Application ID to delete

**Note:** Uses soft deletion - record is marked as deleted but not removed from database (audit trail preserved).

**Response:**
```json
{
  "success": true,
  "message": "Application deleted successfully",
  "application_id": "APPL-001"
}
```

## Integration with Bank Loan Agent

### From loan_chatbot.py:
After form submission, call `create_application`:

```python
# After validation passes
create_application(
  applicant_id=applicant_id,
  age=age,
  income=income,
  employment_type=employment,
  credit_score=credit_score,
  loan_amount=loan_amount,
  tenure_months=tenure,
  existing_liabilities=liabilities,
  location=location,
  status=status
)
```

To retrieve previous applications:
```python
get_application(applicant_id=applicant_id)

# or list all applications for an applicant
list_applications(credit_score_min=700, limit=100)
```

## Error Handling

**Duplicate Application:**
```json
{
  "success": false,
  "error": "Applicant already has an active application",
  "applicant_id": "APPL-001"
}
```

**Not Found:**
```json
{
  "success": false,
  "error": "Application not found"
}
```

**Database Error:**
```json
{
  "success": false,
  "error": "Connection timeout"
}
```

## Database Schema

**Table:** `loan_applications`

| Column | Type | Notes |
|--------|------|-------|
| id | INT | Auto-increment primary key |
| application_id | VARCHAR(50) | Unique identifier (soft-delete aware) |
| application_number | VARCHAR(100) | Human-readable application number |
| applicant_id | VARCHAR(100) | Applicant identifier |
| age | INT | Applicant age |
| income | DECIMAL(15,2) | Annual income |
| employment_type | VARCHAR(50) | Employment type |
| credit_score | INT | Credit score (300-850) |
| loan_amount | DECIMAL(15,2) | Requested loan amount |
| tenure_months | INT | Loan tenure |
| existing_liabilities | DECIMAL(15,2) | Existing liabilities |
| location | VARCHAR(100) | Location |
| status | VARCHAR(20) | Application status |
| approval_probability | FLOAT | Approval probability |
| approval_reason | TEXT | Decision reason |
| application_timestamp | DATETIME | When application was created |
| updated_timestamp | DATETIME | Last update time |
| created_at | DATETIME | Database creation time |
| is_deleted | BOOLEAN | Soft delete flag |

## Usage Examples

### Example 1: Create and retrieve application
```
1. create_application(
     applicant_id: "APPL-12345",
     age: 35,
     income: 80000,
     employment_type: "Salaried",
     credit_score: 750,
     loan_amount: 250000,
     tenure_months: 60,
     existing_liabilities: 40000,
     location: "San Francisco, CA"
   )

2. get_application(applicant_id: "APPL-12345")

3. update_application(
     application_id: "APPL-12345",
     status: "approved",
     approval_probability: 0.92,
     approval_reason: "Strong profile"
   )
```

### Example 2: Analytics queries
```
# Get approval rate by employment type
list_applications(employment_type: "Salaried", status: "approved")
list_applications(employment_type: "Salaried")

# Find high-risk applicants
list_applications(
  credit_score_max: 600,
  status: "pending"
)

# Get recent applications
list_applications(limit: 20, offset: 0)
```

## Performance Tips

1. **Use filters** to reduce result set size
2. **Use pagination** (limit + offset) for large queries
3. **Query by application_id** (indexed) for fastest lookups
4. **Batch operations** when possible
5. **Monitor connection pool** for high-concurrency scenarios

## Troubleshooting

### "Connection refused"
- Verify MySQL is running
- Check DB_HOST, DB_PORT, DB_USER, DB_PASSWORD

### "Database does not exist"
- Verify DB_NAME is set to `test_db`
- Verify database was created with: `CREATE DATABASE test_db;`

### "Access denied for user"
- Verify credentials are correct
- Check MySQL user permissions

### "Unknown tool" error
- Verify MCP server is running
- Check tool name spelling (all lowercase, underscores)
- Restart MCP server after code changes

## Security Notes

- All queries use parameterized statements (prevents SQL injection)
- Credentials stored in environment variables
- Connection pooling for efficiency
- Soft deletes preserve audit trail
- No direct SQL exposure to clients
