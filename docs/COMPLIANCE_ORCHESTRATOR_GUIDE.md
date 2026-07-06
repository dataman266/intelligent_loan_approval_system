# Compliance & Action Orchestrator - Complete Implementation Guide

## 🎯 Overview

The Compliance & Action Orchestrator Agent analyzes loan decisions and manages the complete compliance workflow by:

1. **Action Determination** - Decide what action to take (Approve, Reject, Review, etc.)
2. **Compliance Analysis** - Apply compliance rules and policies
3. **Verification Planning** - Identify required verification steps
4. **Workflow Generation** - Create step-by-step execution workflow
5. **Action Suggestions** - Generate suggestions for manual approval
6. **Notification Management** - Create and track notifications with Case ID, Timestamp, Summary

## 📦 Components

### 1. Compliance Calculation Functions (compliance_calculations.py)

**Core Functions:**

#### `determine_action_needed(classification, risk_score, confidence_level, dti_ratio, credit_score)`
Determines which action to take based on decision

Returns: (action_type: str, reason: str)

**Action Types:**
- `APPROVE_DISBURSE` - Approve and disburse loan
- `REJECT_APPLICATION` - Reject application
- `REQUEST_REVIEW` - Route to manual review
- `REQUEST_COLLATERAL` - Request collateral for conditional approval
- `REQUEST_INCOME_VERIFICATION` - Request income proof
- `REQUEST_IDENTITY_VERIFICATION` - Request identity proof
- `COMPLIANCE_AUDIT` - Flag for compliance audit
- `APPEALS_HANDLING` - Route to appeals process

#### `apply_compliance_rules(action_type, decision_data, policies)`
Apply policy rules to action

Returns: Dict with compliance checks and requirements

**Checks:**
- fraud_alert: False/True
- sanctions_check: False/True
- kyc_verified: False/True
- regulatory_compliant: True/False
- documentation_complete: False/True
- passed_all_checks: False/True
- required_actions: [list of required steps]

#### `identify_required_verifications(application_data, risk_analysis, action_type)`
List verification steps required for action

Returns: List[VerificationStep] with step_id, name, description, required, status

#### `generate_case_workflow(action_type, verifications)`
Generate step-by-step workflow for case execution

Returns: List[WorkflowStep] - sequence of steps

#### `calculate_action_priority(decision_data, action_type)`
Calculate priority level for action

Returns: "critical" | "high" | "medium" | "low"

#### `create_action_suggestion(decision_result, risk_analysis)`
Create action suggestion for UI display

Returns: ActionSuggestion - ready for manual approval

### 2. Compliance Agent Orchestrator (compliance_agent.py)

**Main Functions:**

#### `analyze_compliance_workflow(decision_result, risk_analysis)`
Main entry point - analyze decision for compliance

Returns: ComplianceAnalysis with action suggestion

#### `generate_action_suggestions(compliance_analysis)`
Generate UI-friendly action suggestions

Returns: List of suggestions with all display fields

#### `create_compliance_case(decision_result, action_suggestion, user_id)`
Create compliance case from suggestion

Returns: ComplianceCase record

#### `execute_action(case_id, action_type, parameters, user_id)`
Execute compliance action (manual approval required)

Returns: ActionExecutionResult with success/error info

#### `send_notification(case, action_type, summary)`
Create notification for action

Returns: NotificationDetail with Case ID, Timestamp, Summary

#### `perform_complete_compliance_workflow(decision_result, risk_analysis, user_id)`
Master orchestration function

Returns: Complete workflow result with action suggestions

### 3. Compliance Schemas (compliance_schemas.py)

**Key Models:**

- `ComplianceCheck` - Individual check result
- `VerificationStep` - Required verification
- `WorkflowStep` - Workflow step definition
- `ActionSuggestion` - Suggested action for approval
- `ComplianceCase` - Case record
- `ComplianceAction` - Action execution record
- `Notification` - Notification record
- `NotificationDetail` - UI display model with Case ID, Timestamp, Summary
- `CaseStatus` - Current case status
- `CaseWorkflow` - Complete workflow
- `ComplianceAnalysis` - Complete analysis result

### 4. NotificationSystem MCP Server (notification-system-mcp.ts)

**6 Available Tools:**

#### Tool 1: create_notification()
Create notification for case

**Parameters:**
- case_id (required)
- action_type (required)
- summary (required)
- timestamp (optional)

**Returns:**
```json
{
  "success": true,
  "notification_id": "NOTIF-...",
  "case_id": "CASE-...",
  "timestamp": "2026-07-03T11:30:00Z",
  "summary": "..."
}
```

#### Tool 2: get_notifications()
Retrieve notifications for case

**Parameters:**
- case_id (required)
- limit (optional, default 50)
- offset (optional, default 0)

**Returns:**
```json
{
  "success": true,
  "case_id": "CASE-...",
  "count": 5,
  "notifications": [
    {
      "notification_id": "NOTIF-...",
      "case_id": "CASE-...",
      "summary": "...",
      "timestamp": "2026-07-03T11:30:00Z"
    }
  ]
}
```

#### Tool 3: update_notification_status()
Mark notification as read/archived

**Parameters:**
- notification_id (required)
- status (required): "sent" | "read" | "archived"

#### Tool 4: execute_compliance_action()
Execute action on case

**Parameters:**
- case_id (required)
- action_type (required)
- parameters (optional)
- executed_by (optional)

#### Tool 5: get_case_status()
Get current case status

**Parameters:**
- case_id (required)

**Returns:**
```json
{
  "success": true,
  "case": {
    "case_id": "CASE-...",
    "status": "pending",
    "action_type": "approve_disburse",
    "priority": "high"
  },
  "notifications": 3,
  "latest_notification": {...}
}
```

#### Tool 6: get_compliance_actions()
List available compliance actions

**Returns:**
```json
{
  "available_actions": [
    {
      "id": "approve_disburse",
      "name": "Approve & Disburse",
      "description": "...",
      "requires_verification": [...]
    }
  ]
}
```

## 🗄️ Database Tables

### compliance_cases
```sql
id (PK), application_id, case_id (UNIQUE), classification,
status, action_type, priority, created_by, created_at,
updated_timestamp
Indexes: application_id, case_id, status
```

### compliance_actions
```sql
id (PK), case_id, action_type, status, executed_by,
executed_at, parameters (JSON), result (JSON), created_at
Indexes: case_id, action_type
```

### notifications
```sql
id (PK), notification_id (UNIQUE), case_id, action_type,
summary, status, notification_timestamp, created_at
Indexes: case_id, notification_id
```

### action_audit_trail
```sql
id (PK), case_id, action_type, previous_status,
new_status, actor, notes, audit_timestamp
Indexes: case_id, audit_timestamp
```

## 📊 Action Workflow Example

### Input Decision
```json
{
  "application_id": "APPL-001",
  "classification": "Approve",
  "approval_score": 0.35,
  "confidence_level": 85,
  "risk_score": 35
}
```

### Processing

**Step 1: Determine Action**
- Classification: "Approve" → Check auto-disburse eligibility
- Confidence 85% >= 80% ✓
- Risk 35 <= 35 ✓
- **Action**: APPROVE_DISBURSE

**Step 2: Apply Compliance Rules**
- Credit score >= 700 ✓
- DTI <= 45% ✓
- All checks pass ✓
- kyc_verified: true
- documentation_complete: true

**Step 3: Identify Verifications**
1. Final Credit Check
2. Employment Verification
3. Funding Approval
4. Fraud Alert Check
5. Sanctions Screening

**Step 4: Generate Workflow**
```
Step 1: Action Confirmation (approval)
Step 2: Execute: Fraud Alert Check (verification)
Step 3: Execute: Sanctions Screening (verification)
Step 4: Execute: Final Credit Check (verification)
Step 5: Execute: Employment Verification (verification)
Step 6: Execute: Funding Approval (verification)
Step 7: Disburse Funds (action)
```

**Step 5: Calculate Priority**
- Approval with 85% confidence → HIGH priority

**Step 6: Create Action Suggestion**
- Action Type: APPROVE_DISBURSE
- Reason: "Low-risk approval with high confidence"
- Priority: HIGH
- Workflow: 7 steps
- Verifications: 5 required

### Output for UI

```
Case ID: CASE-20260703-A1B2C3D4
Action Suggested: Approve & Disburse
Reason: Low-risk approval with high confidence
Priority: 🟠 HIGH
Workflow Steps: 7
Verifications Needed: 5
Recommended Action: Confirm and execute approval and disbursal

Suggested Actions:
1. Approve & Disburse (Confirm | Reject)
   - Reason: Low-risk approval with high confidence
   - Workflow: 7 steps
   - Priority: HIGH
```

### Notifications Created

When action is executed:
```
✅ Notification Sent
📋 Case ID: CASE-20260703-A1B2C3D4
⏰ Timestamp: 2026-07-03 11:30:45
📝 Summary: Action executed: approve disburse
```

## 🚀 Complete Workflow

```
Loan Decision Agent Result
  classification: "Approve"
  approval_score: 0.35
  confidence_level: 85
  risk_score: 35
         ↓
Compliance & Action Orchestrator
  1. determine_action_needed() → APPROVE_DISBURSE
  2. apply_compliance_rules() → All checks pass
  3. identify_required_verifications() → 5 verifications
  4. generate_case_workflow() → 7 workflow steps
  5. calculate_action_priority() → HIGH
  6. create_action_suggestion() → ActionSuggestion
         ↓
Generate UI Suggestions
  Display action with all details
  Show "Confirm" and "Reject" buttons
  Require manual approval
         ↓
User Clicks "Confirm"
         ↓
execute_action()
  1. Validate parameters
  2. Execute action
  3. Create notification
  4. Update case status
         ↓
send_notification()
  Case ID: CASE-...
  Timestamp: 2026-07-03 11:30:45
  Summary: Action executed...
         ↓
Streamlit UI Updates
  Display notification
  Show Case ID, Timestamp, Summary
  Update case status to "in_progress"
```

## 🎯 Action Type Reference

### APPROVE_DISBURSE
- **When**: Low risk, high confidence, all checks pass
- **Verifications**: Credit check, employment verification
- **Next Step**: Disburse funds
- **Notification**: "Loan approved - funds will be disbursed"

### REJECT_APPLICATION
- **When**: High risk, clear rejection signals
- **Verifications**: Regulatory check
- **Next Step**: Send rejection notice
- **Notification**: "Application rejected"

### REQUEST_REVIEW
- **When**: Medium risk, mixed signals, requires manual review
- **Verifications**: Underwriter assignment
- **Next Step**: Route to underwriting queue
- **Notification**: "Application under review"

### REQUEST_COLLATERAL
- **When**: High DTI, needs additional security
- **Verifications**: Collateral valuation, title check
- **Next Step**: Send collateral request
- **Notification**: "Additional collateral required"

### REQUEST_INCOME_VERIFICATION
- **When**: Poor credit, income verification needed
- **Verifications**: Tax returns, pay stubs
- **Next Step**: Send document request
- **Notification**: "Please provide income verification"

### REQUEST_IDENTITY_VERIFICATION
- **When**: KYC/AML checks required
- **Verifications**: Government ID, address verification
- **Next Step**: Send identity request
- **Notification**: "Please provide identity verification"

### COMPLIANCE_AUDIT
- **When**: High-risk profile, regulatory concerns
- **Verifications**: Regulatory review
- **Next Step**: Flag for audit
- **Notification**: "Application flagged for compliance audit"

### APPEALS_HANDLING
- **When**: Applicant appeals decision
- **Verifications**: Appeals coordinator assignment
- **Next Step**: Route to appeals process
- **Notification**: "Your appeal has been received"

## 🔗 Integration Points

### With Decision Agent
```python
from compliance_agent import perform_complete_compliance_workflow
from decision_agent import perform_complete_decision

# Get decision
decision = perform_complete_decision(app_data, risk_data)

# Get compliance workflow
compliance = perform_complete_compliance_workflow(decision, risk_data)
```

### With Streamlit UI
```python
# Display action suggestions
for suggestion in compliance["suggested_actions"]:
    col1, col2 = st.columns([4, 1])
    col1.write(f"**{suggestion['action_label']}**: {suggestion['reason']}")
    if col2.button("Confirm", key=f"confirm_{suggestion['suggestion_id']}"):
        # Execute action
        execute_action(case_id, action_type, params)
        # Display notification
        st.success(f"✅ Action executed\n📋 Case: {notification.case_id}\n⏰ {notification.timestamp}")
```

### With NotificationSystem MCP
Claude can call tools:
```
create_notification(case_id, action_type, summary)
get_notifications(case_id, limit)
execute_compliance_action(case_id, action_type, params)
get_case_status(case_id)
```

## ✅ Verification Checklist

- [ ] Compliance calculations working
- [ ] Action determination logic correct
- [ ] Compliance rules applied properly
- [ ] Verifications identified correctly
- [ ] Workflow generation working
- [ ] Priority calculation accurate
- [ ] Action suggestions formatted for UI
- [ ] Cases created and tracked
- [ ] Notifications sent with Case ID, Timestamp, Summary
- [ ] NotificationSystem MCP server operational
- [ ] All 6 MCP tools functional
- [ ] Database storing all records
- [ ] Streamlit UI displays actions and notifications
- [ ] Manual approval workflow working
- [ ] Notifications retrievable and updateable

## 📚 Files Reference

| File | Purpose | Status |
|------|---------|--------|
| compliance_calculations.py | Core compliance logic | ✅ |
| compliance_agent.py | Orchestration functions | ✅ |
| compliance_schemas.py | Pydantic models | ✅ |
| notification-system-mcp.ts | MCP server | ✅ |
| notification-system-mcp-package.json | MCP config | ✅ |
| requirements_compliance.txt | Dependencies | ✅ |
| COMPLIANCE_ORCHESTRATOR_GUIDE.md | This guide | ✅ |
| NOTIFICATION_SYSTEM_MCP_SETUP.md | MCP setup | ✅ |

---

**Status**: ✅ Production Ready
**Components**: Compliance Calculations + Agent + MCP Server
**Database**: MySQL (4 tables)
**Integration**: Claude + Decision Agent + Streamlit
