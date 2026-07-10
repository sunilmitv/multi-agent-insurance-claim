"""
LangGraph StateGraph - Multi-Agent Insurance Claim Processing Workflow
"""

from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from datetime import datetime, date


# ─────────────────────────────────────────────
# LangGraph State Definition (TypedDict)
# ─────────────────────────────────────────────

class ClaimState(TypedDict):
    # Input
    claim_id: str
    customer_name: str
    policy_number: str
    claim_type: str
    claim_amount: float
    incident_date: str
    description: str
    documents_uploaded: List[str]

    # Node outputs
    missing_documents: List[str]
    validation_status: str
    validation_reason: str
    policy_status: str
    coverage_amount: float
    policy_eligible: bool
    coverage_reason: str
    document_status: str
    fraud_score: int
    fraud_indicators: List[str]
    risk_score: int
    risk_level: str
    recommendation: str
    recommendation_reason: str
    reviewer_decision: str
    reviewer_comments: str
    final_decision: str
    audit_log: List[str]
    graph_path: List[str]


# ─────────────────────────────────────────────
# Utility
# ─────────────────────────────────────────────

def _log(state: ClaimState, node: str, status: str, reason: str) -> ClaimState:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{ts}] Node: {node} | Status: {status} | {reason}"
    audit = list(state.get("audit_log") or [])
    audit.append(entry)
    path = list(state.get("graph_path") or [])
    path.append(node)
    return {**state, "audit_log": audit, "graph_path": path}


# ─────────────────────────────────────────────
# Node 1: Claim Validation
# ─────────────────────────────────────────────

VALID_CLAIM_TYPES = {"HEALTH", "MOTOR", "PROPERTY", "LIFE", "TRAVEL", "ACCIDENT"}


def claim_validation_node(state: ClaimState) -> ClaimState:
    reasons = []

    if not str(state.get("claim_id", "")).strip():
        reasons.append("Missing claim ID")
    if not str(state.get("customer_name", "")).strip():
        reasons.append("Missing customer name")
    if not str(state.get("policy_number", "")).strip():
        reasons.append("Missing policy number")
    if str(state.get("claim_type", "")).upper() not in VALID_CLAIM_TYPES:
        reasons.append(f"Invalid claim type '{state.get('claim_type')}'. Valid: {VALID_CLAIM_TYPES}")
    amount = float(state.get("claim_amount") or 0)
    if amount <= 0:
        reasons.append("Claim amount must be greater than 0")
    if amount > 10_000_000:
        reasons.append("Claim amount exceeds maximum limit of 10,000,000")
    inc_date_str = state.get("incident_date", "")
    if not inc_date_str:
        reasons.append("Missing incident date")
    else:
        try:
            inc_date = datetime.strptime(inc_date_str, "%Y-%m-%d").date()
            if inc_date > date.today():
                reasons.append("Incident date cannot be in the future")
            if (date.today() - inc_date).days > 365:
                reasons.append("Incident date older than 1 year - may be time-barred")
        except ValueError:
            reasons.append("Invalid incident date format (expected YYYY-MM-DD)")
    if len(str(state.get("description", ""))) < 20:
        reasons.append("Description too short (minimum 20 characters)")

    if reasons:
        status = "FAIL"
        reason = "Validation failed: " + "; ".join(reasons)
    else:
        status = "PASS"
        reason = "All mandatory fields validated successfully. Claim type, amount, and date are within limits."

    state = _log(state, "CLAIM_VALIDATION", status, reason)
    return {**state, "validation_status": status, "validation_reason": reason}


# ─────────────────────────────────────────────
# Node 2: Policy Verification
# ─────────────────────────────────────────────

POLICY_DB = {
    "POL-001": {"status": "ACTIVE",   "coverage": 500000,  "active": True,  "type": "HEALTH"},
    "POL-002": {"status": "ACTIVE",   "coverage": 200000,  "active": True,  "type": "MOTOR"},
    "POL-003": {"status": "EXPIRED",  "coverage": 300000,  "active": False, "type": "PROPERTY"},
    "POL-004": {"status": "ACTIVE",   "coverage": 1000000, "active": True,  "type": "LIFE"},
    "POL-005": {"status": "ACTIVE",   "coverage": 150000,  "active": True,  "type": "TRAVEL"},
    "POL-006": {"status": "LAPSED",   "coverage": 400000,  "active": False, "type": "HEALTH"},
    "POL-007": {"status": "ACTIVE",   "coverage": 750000,  "active": True,  "type": "ACCIDENT"},
    "POL-008": {"status": "ACTIVE",   "coverage": 250000,  "active": True,  "type": "MOTOR"},
    "POL-FRAUD-01": {"status": "ACTIVE", "coverage": 100000, "active": True, "type": "HEALTH"},
}


def policy_verification_node(state: ClaimState) -> ClaimState:
    policy_number = state.get("policy_number", "")
    policy = POLICY_DB.get(policy_number)
    amount = float(state.get("claim_amount") or 0)

    if not policy:
        eligible, coverage, p_status = False, 0.0, "NOT_FOUND"
        reason = f"Policy '{policy_number}' not found in records."
    elif not policy["active"]:
        eligible, coverage, p_status = False, float(policy["coverage"]), policy["status"]
        reason = f"Policy is {policy['status']}. Premium payments may be overdue."
    elif amount > policy["coverage"]:
        eligible, coverage, p_status = False, float(policy["coverage"]), policy["status"]
        reason = f"Claim amount ({amount:,.0f}) exceeds coverage limit ({policy['coverage']:,.0f})."
    elif policy["type"].upper() != str(state.get("claim_type", "")).upper():
        eligible, coverage, p_status = False, float(policy["coverage"]), policy["status"]
        reason = f"Policy covers {policy['type']} claims only; submitted type is {state.get('claim_type')}."
    else:
        eligible, coverage, p_status = True, float(policy["coverage"]), policy["status"]
        reason = f"Policy active. Coverage: {policy['coverage']:,.0f}. Amount within limits. Type matched."

    state = _log(state, "POLICY_VERIFICATION", "PASS" if eligible else "FAIL", reason)
    return {**state, "policy_status": p_status, "coverage_amount": coverage,
            "policy_eligible": eligible, "coverage_reason": reason}


# ─────────────────────────────────────────────
# Node 3: Document Verification
# ─────────────────────────────────────────────

REQUIRED_DOCS = {
    "HEALTH":   ["Hospital Report", "Medical Bills", "Discharge Summary", "Doctor Prescription"],
    "MOTOR":    ["Police FIR", "Repair Estimate", "RC Book", "Driving License"],
    "PROPERTY": ["Police FIR", "Property Damage Photos", "Repair Estimate", "Ownership Proof"],
    "LIFE":     ["Death Certificate", "Post Mortem Report", "Nominee ID Proof", "Original Policy Document"],
    "TRAVEL":   ["Travel Itinerary", "Cancellation Proof", "Medical Report", "Travel Insurance Card"],
    "ACCIDENT": ["Police FIR", "Hospital Report", "Accident Photos", "Witness Statement"],
}


def document_verification_node(state: ClaimState) -> ClaimState:
    claim_type = str(state.get("claim_type", "")).upper()
    required = REQUIRED_DOCS.get(claim_type, ["Policy Document", "Incident Report"])
    uploaded_lower = [d.lower() for d in (state.get("documents_uploaded") or [])]

    missing = []
    for doc in required:
        key = doc.split()[0].lower()
        if not any(key in u for u in uploaded_lower):
            missing.append(doc)

    if not missing:
        doc_status = "COMPLETE"
        reason = f"All required documents present: {', '.join(required)}"
    elif len(missing) == 1:
        doc_status = "PARTIAL"
        reason = f"Missing 1 document: {missing[0]}. Uploaded: {', '.join(state.get('documents_uploaded') or [])}"
    else:
        doc_status = "INCOMPLETE"
        reason = f"Missing {len(missing)} documents: {', '.join(missing)}. Uploaded: {', '.join(state.get('documents_uploaded') or [])}"

    state = _log(state, "DOCUMENT_VERIFICATION", doc_status, reason)
    return {**state, "missing_documents": missing, "document_status": doc_status}


# ─────────────────────────────────────────────
# Node 4: Fraud Detection
# ─────────────────────────────────────────────

SUSPICIOUS_KEYWORDS = [
    "fire", "theft", "stolen", "total loss", "complete damage",
    "emergency", "urgent", "cash only", "no receipt", "suspicious"
]


def fraud_detection_node(state: ClaimState) -> ClaimState:
    indicators = []
    score = 0
    amount = float(state.get("claim_amount") or 0)

    if amount > 300000:
        indicators.append(f"High claim amount: {amount:,.2f}")
        score += 20

    description = str(state.get("description", "")).lower()
    found_kw = [kw for kw in SUSPICIOUS_KEYWORDS if kw in description]
    if found_kw:
        indicators.append(f"Suspicious keywords in description: {', '.join(found_kw)}")
        score += min(len(found_kw) * 10, 25)

    if not state.get("documents_uploaded"):
        indicators.append("No documents uploaded - high fraud risk")
        score += 15

    inc_date_str = state.get("incident_date", "")
    if inc_date_str:
        try:
            inc_date = datetime.strptime(inc_date_str, "%Y-%m-%d").date()
            days_old = (date.today() - inc_date).days
            if days_old > 180:
                indicators.append(f"Claim filed {days_old} days after incident (very delayed)")
                score += 20
            elif days_old > 30:
                indicators.append(f"Claim filed {days_old} days after incident (delayed filing)")
                score += 10
        except ValueError:
            pass

    score = min(score, 100)
    fraud_level = "HIGH_RISK" if score > 60 else "MEDIUM_RISK" if score > 30 else "LOW_RISK"
    reason = (f"No fraud indicators detected. Score: {score}" if not indicators
              else f"Fraud indicators: {'; '.join(indicators)}. Score: {score}/100")

    state = _log(state, "FRAUD_DETECTION", fraud_level, reason)
    return {**state, "fraud_score": score, "fraud_indicators": indicators}


# ─────────────────────────────────────────────
# Node 5: Risk Assessment
# ─────────────────────────────────────────────

def risk_assessment_node(state: ClaimState) -> ClaimState:
    score = 0
    fraud_score = int(state.get("fraud_score") or 0)
    score += int(fraud_score * 0.40)

    amount = float(state.get("claim_amount") or 0)
    if amount > 500000:
        score += 25
    elif amount > 200000:
        score += 15
    else:
        score += 5

    if not state.get("policy_eligible", True):
        score += 20

    missing = state.get("missing_documents") or []
    score += min(len(missing) * 8, 20)

    claim_type = str(state.get("claim_type", "")).upper()
    type_scores = {"LIFE": 15, "PROPERTY": 10, "MOTOR": 8, "HEALTH": 5, "ACCIDENT": 8, "TRAVEL": 3}
    score += type_scores.get(claim_type, 3)

    score = min(score, 100)
    risk_level = "LOW" if score < 40 else "MEDIUM" if score <= 70 else "HIGH"

    reason = (
        f"Risk Score: {score}/100 ({risk_level} risk). "
        f"Fraud contribution: {int(fraud_score * 0.40)} pts | "
        f"Amount contribution: {25 if amount > 500000 else 15 if amount > 200000 else 5} pts | "
        f"Missing docs: {min(len(missing)*8,20)} pts | "
        f"Claim type ({claim_type}): {type_scores.get(claim_type,3)} pts"
    )

    state = _log(state, "RISK_ASSESSMENT", f"{risk_level}_RISK", reason)
    return {**state, "risk_score": score, "risk_level": risk_level}


# ─────────────────────────────────────────────
# Node 6: Recommendation
# ─────────────────────────────────────────────

def recommendation_node(state: ClaimState) -> ClaimState:
    reasons = []
    recommendation = ""

    if state.get("validation_status") == "FAIL":
        recommendation = "REJECTED"
        reasons.append(f"Claim validation failed: {state.get('validation_reason')}")
    elif not state.get("policy_eligible", True):
        recommendation = "REJECTED"
        reasons.append(f"Policy not eligible: {state.get('coverage_reason')}")
    elif int(state.get("fraud_score") or 0) > 60:
        recommendation = "MANUAL_REVIEW"
        reasons.append(f"High fraud score ({state.get('fraud_score')}/100). Investigation required.")
        if state.get("fraud_indicators"):
            reasons.append(f"Indicators: {'; '.join(state['fraud_indicators'])}")
    elif state.get("missing_documents"):
        recommendation = "MANUAL_REVIEW"
        reasons.append(f"Missing documents: {', '.join(state['missing_documents'])}. Officer review needed.")
    elif int(state.get("risk_score") or 0) < 40:
        recommendation = "APPROVED"
        reasons.append(f"Low risk score ({state.get('risk_score')}/100). All checks passed.")
        reasons.append("Policy eligible, documents complete, fraud score acceptable.")
    elif int(state.get("risk_score") or 0) <= 70:
        recommendation = "MANUAL_REVIEW"
        reasons.append(f"Borderline risk score ({state.get('risk_score')}/100). Human assessment required.")
    else:
        recommendation = "MANUAL_REVIEW"
        reasons.append(f"High risk score ({state.get('risk_score')}/100). Officer validation required.")

    rec_reason = " | ".join(reasons)
    final_decision = recommendation if recommendation != "MANUAL_REVIEW" else "PENDING_REVIEW"

    state = _log(state, "RECOMMENDATION", recommendation, rec_reason)
    if recommendation != "MANUAL_REVIEW":
        state = _log(state, "FINAL_DECISION", recommendation, "Auto-decided by agent pipeline.")

    return {**state, "recommendation": recommendation,
            "recommendation_reason": rec_reason, "final_decision": final_decision}


# ─────────────────────────────────────────────
# Node 7: Human Review (HITL)
# ─────────────────────────────────────────────

def human_review_node(state: ClaimState) -> ClaimState:
    """
    This node is a placeholder in the graph. In the Streamlit UI,
    the reviewer submits a decision which is injected back into state.
    The node records the pending status in the audit log.
    """
    state = _log(state, "HUMAN_REVIEW", "PENDING",
                 "Claim routed to manual review queue. Awaiting officer decision.")
    return {**state, "final_decision": "PENDING_REVIEW"}


def apply_human_review(state: ClaimState, decision: str, comments: str) -> ClaimState:
    """Called from Streamlit when reviewer submits a decision."""
    valid = {"APPROVED", "REJECTED", "REQUEST_DOCUMENTS"}
    decision = decision.upper().strip()
    if decision not in valid:
        raise ValueError(f"Invalid decision '{decision}'. Must be one of {valid}")

    final = "PENDING_DOCUMENTS" if decision == "REQUEST_DOCUMENTS" else decision
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{ts}] Node: HUMAN_REVIEW_DECISION | Status: {decision} | Comments: {comments or 'N/A'}"
    audit = list(state.get("audit_log") or [])
    audit.append(entry)
    entry2 = f"[{ts}] Node: FINAL_DECISION | Status: {final} | Decision recorded after human review."
    audit.append(entry2)
    path = list(state.get("graph_path") or [])
    path.append("HUMAN_REVIEW_DECISION")
    path.append("FINAL_DECISION")

    return {**state, "reviewer_decision": decision, "reviewer_comments": comments,
            "final_decision": final, "audit_log": audit, "graph_path": path}


# ─────────────────────────────────────────────
# Conditional Routing Functions
# ─────────────────────────────────────────────

def route_after_validation(state: ClaimState) -> str:
    if state.get("validation_status") == "FAIL":
        return "recommendation"
    return "policy_verification"


def route_after_policy(state: ClaimState) -> str:
    if not state.get("policy_eligible", True):
        return "recommendation"
    return "document_verification"


def route_after_recommendation(state: ClaimState) -> str:
    rec = state.get("recommendation", "")
    if rec == "APPROVED":
        return END
    elif rec == "REJECTED":
        return END
    else:
        return "human_review"


# ─────────────────────────────────────────────
# Build LangGraph StateGraph
# ─────────────────────────────────────────────

def build_claim_graph():
    graph = StateGraph(ClaimState)

    # Add nodes
    graph.add_node("claim_validation",      claim_validation_node)
    graph.add_node("policy_verification",   policy_verification_node)
    graph.add_node("document_verification", document_verification_node)
    graph.add_node("fraud_detection",       fraud_detection_node)
    graph.add_node("risk_assessment",       risk_assessment_node)
    graph.add_node("recommendation",        recommendation_node)
    graph.add_node("human_review",          human_review_node)

    # Entry point
    graph.set_entry_point("claim_validation")

    # Conditional edge after validation
    graph.add_conditional_edges(
        "claim_validation",
        route_after_validation,
        {"recommendation": "recommendation", "policy_verification": "policy_verification"}
    )

    # Conditional edge after policy
    graph.add_conditional_edges(
        "policy_verification",
        route_after_policy,
        {"recommendation": "recommendation", "document_verification": "document_verification"}
    )

    # Normal edges
    graph.add_edge("document_verification", "fraud_detection")
    graph.add_edge("fraud_detection",       "risk_assessment")
    graph.add_edge("risk_assessment",       "recommendation")

    # Conditional edge after recommendation
    graph.add_conditional_edges(
        "recommendation",
        route_after_recommendation,
        {END: END, "human_review": "human_review"}
    )

    # Human review ends the graph (decision applied externally via Streamlit)
    graph.add_edge("human_review", END)

    return graph.compile()


# Compiled graph (singleton)
claim_graph = build_claim_graph()


def run_claim_workflow(claim_input: dict) -> ClaimState:
    """Run the full LangGraph workflow and return final state."""
    initial_state: ClaimState = {
        "claim_id":           claim_input.get("claim_id", ""),
        "customer_name":      claim_input.get("customer_name", ""),
        "policy_number":      claim_input.get("policy_number", ""),
        "claim_type":         str(claim_input.get("claim_type", "")).upper(),
        "claim_amount":       float(claim_input.get("claim_amount", 0)),
        "incident_date":      claim_input.get("incident_date", ""),
        "description":        claim_input.get("description", ""),
        "documents_uploaded": claim_input.get("documents_uploaded", []),
        "missing_documents":  [],
        "validation_status":  "",
        "validation_reason":  "",
        "policy_status":      "",
        "coverage_amount":    0.0,
        "policy_eligible":    True,
        "coverage_reason":    "",
        "document_status":    "",
        "fraud_score":        0,
        "fraud_indicators":   [],
        "risk_score":         0,
        "risk_level":         "",
        "recommendation":     "",
        "recommendation_reason": "",
        "reviewer_decision":  "",
        "reviewer_comments":  "",
        "final_decision":     "",
        "audit_log":          [],
        "graph_path":         [],
    }
    result = claim_graph.invoke(initial_state)
    return result
