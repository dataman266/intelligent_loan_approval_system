"""
Compliance & Action Orchestrator Calculations

Core compliance logic independent of frameworks.
Determines actions, applies rules, identifies verifications, and generates workflows.
"""

from typing import Dict, List, Tuple, Any
from enum import Enum


class ActionType(Enum):
    """Supported compliance action types."""
    APPROVE_DISBURSE = "approve_disburse"
    REJECT_APPLICATION = "reject_application"
    REQUEST_REVIEW = "request_review"
    REQUEST_COLLATERAL = "request_collateral"
    REQUEST_INCOME_VERIFICATION = "request_income_verification"
    REQUEST_IDENTITY_VERIFICATION = "request_identity_verification"
    COMPLIANCE_AUDIT = "compliance_audit"
    APPEALS_HANDLING = "appeals_handling"


class Priority(Enum):
    """Action priority levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


def determine_action_needed(
    classification: str,
    risk_score: float,
    confidence_level: float,
    dti_ratio: float = None,
    credit_score: int = None
) -> Tuple[str, str]:
    """
    Determine which action to take based on decision classification.

    Args:
        classification: Approve/Reject/Review from decision agent
        risk_score: 0-100 risk score
        confidence_level: 0-100 confidence
        dti_ratio: Optional DTI ratio for additional checks
        credit_score: Optional credit score for additional checks

    Returns:
        Tuple of (action_type: str, reason: str)
    """
    if classification == "Approve":
        # Check if auto-disburse eligible
        if confidence_level >= 80 and risk_score <= 35:
            return (ActionType.APPROVE_DISBURSE.value, "Low-risk approval with high confidence")
        else:
            return (ActionType.REQUEST_REVIEW.value, "Approval requires manual review before disbursal")

    elif classification == "Reject":
        return (ActionType.REJECT_APPLICATION.value, "Application does not meet approval criteria")

    else:  # Review
        # Determine specific review reason
        if dti_ratio and dti_ratio > 50:
            return (ActionType.REQUEST_COLLATERAL.value, "High DTI requires collateral evaluation")
        elif credit_score and credit_score < 650:
            return (ActionType.REQUEST_INCOME_VERIFICATION.value, "Poor credit requires income verification")
        elif risk_score > 60:
            return (ActionType.COMPLIANCE_AUDIT.value, "High-risk profile requires compliance audit")
        else:
            return (ActionType.REQUEST_REVIEW.value, "Application requires manual underwriting review")


def apply_compliance_rules(
    action_type: str,
    decision_data: Dict[str, Any],
    policies: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Apply compliance rules to action type and decision data.

    Args:
        action_type: Type of action to execute
        decision_data: Decision and risk analysis data
        policies: Optional policy overrides

    Returns:
        Dict with compliance checks and requirements
    """
    if policies is None:
        policies = {
            "min_credit_auto_disburse": 700,
            "max_dti_auto_disburse": 45,
            "min_confidence_disburse": 80,
            "max_dti_request_collateral": 50,
            "min_credit_income_verification": 650,
            "max_risk_score_review": 60,
        }

    checks = {
        "fraud_alert": False,
        "sanctions_check": False,
        "kyc_verified": False,
        "regulatory_compliant": True,
        "documentation_complete": False,
        "passed_all_checks": True,
        "required_actions": []
    }

    credit_score = decision_data.get("credit_score", 0)
    dti_ratio = decision_data.get("dti_ratio", 0)
    risk_score = decision_data.get("risk_score", 0)
    anomalies = decision_data.get("anomalies_detected", [])

    # Check for critical anomalies (fraud indicators)
    critical_anomalies = [a for a in anomalies if a.get("severity") == "critical"]
    if critical_anomalies:
        checks["fraud_alert"] = True
        checks["required_actions"].append("Manual fraud investigation required")
        checks["passed_all_checks"] = False

    # Disbursal checks
    if action_type == ActionType.APPROVE_DISBURSE.value:
        if credit_score < policies["min_credit_auto_disburse"]:
            checks["required_actions"].append(f"Credit score ({credit_score}) below auto-disburse minimum ({policies['min_credit_auto_disburse']})")
            checks["passed_all_checks"] = False

        if dti_ratio > policies["max_dti_auto_disburse"]:
            checks["required_actions"].append(f"DTI ({dti_ratio}%) exceeds auto-disburse limit ({policies['max_dti_auto_disburse']}%)")
            checks["passed_all_checks"] = False

        checks["kyc_verified"] = True
        checks["documentation_complete"] = True

    # Rejection checks
    elif action_type == ActionType.REJECT_APPLICATION.value:
        checks["regulatory_compliant"] = True
        checks["required_actions"].append("Document rejection reason for compliance")

    # Review routing checks
    elif action_type == ActionType.REQUEST_REVIEW.value:
        if credit_score < 650:
            checks["required_actions"].append("Manual review recommended for credit profile")
        if dti_ratio > 45:
            checks["required_actions"].append("Manual review required for high DTI")
        if risk_score > 55:
            checks["required_actions"].append("Risk score requires underwriter evaluation")

    # Collateral checks
    elif action_type == ActionType.REQUEST_COLLATERAL.value:
        checks["required_actions"].append("Collateral appraisal required")
        checks["required_actions"].append("Title verification needed")
        checks["documentation_complete"] = False

    # Income verification checks
    elif action_type == ActionType.REQUEST_INCOME_VERIFICATION.value:
        checks["required_actions"].append("Recent tax returns required")
        checks["required_actions"].append("Pay stubs required")
        checks["documentation_complete"] = False

    # Identity verification checks
    elif action_type == ActionType.REQUEST_IDENTITY_VERIFICATION.value:
        checks["kyc_verified"] = False
        checks["required_actions"].append("Valid government ID required")
        checks["required_actions"].append("Address verification needed")

    # Compliance audit checks
    elif action_type == ActionType.COMPLIANCE_AUDIT.value:
        checks["required_actions"].append("Full compliance audit scheduled")
        checks["required_actions"].append("Regulatory review initiated")
        checks["regulatory_compliant"] = False

    return checks


def identify_required_verifications(
    application_data: Dict[str, Any],
    risk_analysis: Dict[str, Any],
    action_type: str
) -> List[Dict[str, Any]]:
    """
    Identify required verification steps for the action.

    Args:
        application_data: Application details
        risk_analysis: Risk analysis results
        action_type: Type of action being taken

    Returns:
        List of required verification steps
    """
    verifications = []
    anomalies = risk_analysis.get("anomalies_detected", [])

    # Base verifications for all actions
    base_verifications = [
        {
            "step_id": "fraud_check",
            "name": "Fraud Alert Check",
            "description": "Verify no fraud alerts",
            "required": True,
            "status": "pending"
        },
        {
            "step_id": "sanctions_check",
            "name": "Sanctions Screening",
            "description": "Screen against sanctions lists",
            "required": True,
            "status": "pending"
        }
    ]

    verifications.extend(base_verifications)

    # Action-specific verifications
    if action_type == ActionType.APPROVE_DISBURSE.value:
        verifications.extend([
            {
                "step_id": "final_credit_check",
                "name": "Final Credit Check",
                "description": "Final credit verification before disbursement",
                "required": True,
                "status": "pending"
            },
            {
                "step_id": "employment_verification",
                "name": "Employment Verification",
                "description": "Verify current employment",
                "required": True,
                "status": "pending"
            },
            {
                "step_id": "funding_approval",
                "name": "Funding Approval",
                "description": "Obtain final funding authorization",
                "required": True,
                "status": "pending"
            }
        ])

    elif action_type == ActionType.REQUEST_COLLATERAL.value:
        verifications.extend([
            {
                "step_id": "collateral_valuation",
                "name": "Collateral Valuation",
                "description": "Professional appraisal of collateral",
                "required": True,
                "status": "pending"
            },
            {
                "step_id": "title_check",
                "name": "Title Verification",
                "description": "Verify clear title to collateral",
                "required": True,
                "status": "pending"
            },
            {
                "step_id": "lien_search",
                "name": "Lien Search",
                "description": "Search for existing liens",
                "required": True,
                "status": "pending"
            }
        ])

    elif action_type == ActionType.REQUEST_INCOME_VERIFICATION.value:
        verifications.extend([
            {
                "step_id": "tax_returns",
                "name": "Tax Return Review",
                "description": "Review last 2 years of tax returns",
                "required": True,
                "status": "pending"
            },
            {
                "step_id": "pay_stubs",
                "name": "Pay Stub Verification",
                "description": "Verify recent pay stubs",
                "required": True,
                "status": "pending"
            },
            {
                "step_id": "employment_letter",
                "name": "Employment Letter",
                "description": "Obtain employment verification letter",
                "required": True,
                "status": "pending"
            }
        ])

    elif action_type == ActionType.REQUEST_IDENTITY_VERIFICATION.value:
        verifications.extend([
            {
                "step_id": "government_id",
                "name": "Government ID Verification",
                "description": "Verify valid government-issued ID",
                "required": True,
                "status": "pending"
            },
            {
                "step_id": "address_verification",
                "name": "Address Verification",
                "description": "Verify current address",
                "required": True,
                "status": "pending"
            },
            {
                "step_id": "ssn_verification",
                "name": "SSN Verification",
                "description": "Verify Social Security Number",
                "required": True,
                "status": "pending"
            }
        ])

    # Add anomaly-specific verifications
    if anomalies:
        critical_anomalies = [a for a in anomalies if a.get("severity") == "critical"]
        if critical_anomalies:
            verifications.insert(0, {
                "step_id": "anomaly_review",
                "name": "Critical Anomaly Review",
                "description": f"Review {len(critical_anomalies)} critical anomalies detected",
                "required": True,
                "status": "pending"
            })

    return verifications


def generate_case_workflow(
    action_type: str,
    verifications: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Generate step-by-step workflow for case execution.

    Args:
        action_type: Type of action
        verifications: Required verification steps

    Returns:
        List of workflow steps in sequence
    """
    workflow = []
    step_num = 1

    # Initial step
    workflow.append({
        "step": step_num,
        "name": "Action Confirmation",
        "description": f"Confirm {action_type} action",
        "type": "approval",
        "status": "pending"
    })
    step_num += 1

    # Verifications
    for verification in verifications:
        workflow.append({
            "step": step_num,
            "name": f"Execute: {verification['name']}",
            "description": verification["description"],
            "type": "verification",
            "verification_id": verification["step_id"],
            "status": "pending"
        })
        step_num += 1

    # Final step based on action
    if action_type == ActionType.APPROVE_DISBURSE.value:
        workflow.append({
            "step": step_num,
            "name": "Disburse Funds",
            "description": "Transfer loan funds to applicant",
            "type": "action",
            "status": "pending"
        })
    elif action_type == ActionType.REJECT_APPLICATION.value:
        workflow.append({
            "step": step_num,
            "name": "Send Rejection Notice",
            "description": "Notify applicant of rejection",
            "type": "notification",
            "status": "pending"
        })
    else:
        workflow.append({
            "step": step_num,
            "name": "Notify Applicant",
            "description": f"Send notification regarding {action_type}",
            "type": "notification",
            "status": "pending"
        })

    return workflow


def calculate_action_priority(
    decision_data: Dict[str, Any],
    action_type: str
) -> str:
    """
    Calculate priority level for action execution.

    Args:
        decision_data: Decision and risk analysis data
        action_type: Type of action

    Returns:
        Priority level (Critical/High/Medium/Low)
    """
    risk_score = decision_data.get("risk_score", 50)
    confidence_level = decision_data.get("confidence_level", 50)
    anomalies = decision_data.get("anomalies_detected", [])
    critical_anomalies = len([a for a in anomalies if a.get("severity") == "critical"])

    # Critical: High risk with critical anomalies or rejections
    if critical_anomalies > 0 or (action_type == ActionType.REJECT_APPLICATION.value and risk_score > 70):
        return Priority.CRITICAL.value

    # High: Approvals with low confidence or high risk
    if action_type == ActionType.APPROVE_DISBURSE.value and (confidence_level < 80 or risk_score > 50):
        return Priority.HIGH.value

    # High: Compliance audits or collateral requests
    if action_type in [ActionType.COMPLIANCE_AUDIT.value, ActionType.REQUEST_COLLATERAL.value]:
        return Priority.HIGH.value

    # Medium: Reviews and verifications
    if action_type in [ActionType.REQUEST_REVIEW.value, ActionType.REQUEST_INCOME_VERIFICATION.value]:
        return Priority.MEDIUM.value

    # Low: Other actions
    return Priority.LOW.value


def create_action_suggestion(
    decision_result: Dict[str, Any],
    risk_analysis: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create a suggested action for manual approval.

    Args:
        decision_result: Complete decision result
        risk_analysis: Risk analysis data

    Returns:
        Action suggestion ready for UI display and confirmation
    """
    classification = decision_result.get("classification", "Review")
    approval_score = decision_result.get("approval_score", 0.5)
    confidence_level = decision_result.get("confidence_level", 50)
    risk_score = decision_result.get("risk_score", 50)

    # Combine data
    decision_data = {
        **decision_result,
        **risk_analysis
    }

    # Determine action
    action_type, reason = determine_action_needed(
        classification,
        risk_score,
        confidence_level,
        risk_analysis.get("dti_ratio"),
        decision_result.get("application_data", {}).get("credit_score")
    )

    # Apply compliance rules
    compliance_checks = apply_compliance_rules(action_type, decision_data)

    # Identify verifications
    application_data = decision_result.get("application_data", {})
    verifications = identify_required_verifications(
        application_data,
        risk_analysis,
        action_type
    )

    # Generate workflow
    workflow = generate_case_workflow(action_type, verifications)

    # Calculate priority
    priority = calculate_action_priority(decision_data, action_type)

    # Build suggestion
    suggestion = {
        "application_id": decision_result.get("application_id"),
        "action_type": action_type,
        "reason": reason,
        "priority": priority,
        "classification": classification,
        "approval_score": approval_score,
        "confidence_level": confidence_level,
        "risk_score": risk_score,
        "compliance_checks": compliance_checks,
        "required_verifications": verifications,
        "workflow": workflow,
        "summary": f"{action_type}: {reason}",
        "requires_manual_approval": True,
        "can_auto_execute": False
    }

    return suggestion


def analyze_compliance(
    decision_result: Dict[str, Any],
    risk_analysis: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Complete compliance analysis of a decision.

    Args:
        decision_result: Decision agent result
        risk_analysis: Risk analysis result

    Returns:
        Complete compliance analysis
    """
    application_id = decision_result.get("application_id")
    classification = decision_result.get("classification")

    # Create action suggestion
    action_suggestion = create_action_suggestion(decision_result, risk_analysis)

    return {
        "application_id": application_id,
        "classification": classification,
        "action_suggestion": action_suggestion,
        "compliance_ready": True,
        "timestamp": None  # Will be set by agent
    }
