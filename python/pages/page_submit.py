"""
Page 1 - Claim Submission Portal
"""

import streamlit as st
from datetime import date, timedelta
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.claim_graph import run_claim_workflow

CLAIM_TYPES = ["HEALTH", "MOTOR", "PROPERTY", "LIFE", "TRAVEL", "ACCIDENT"]

DOCUMENT_OPTIONS = {
    "HEALTH":   ["Hospital Report", "Medical Bills", "Discharge Summary", "Doctor Prescription"],
    "MOTOR":    ["Police FIR", "Repair Estimate", "RC Book", "Driving License"],
    "PROPERTY": ["Police FIR", "Property Damage Photos", "Repair Estimate", "Ownership Proof"],
    "LIFE":     ["Death Certificate", "Post Mortem Report", "Nominee ID Proof", "Original Policy Document"],
    "TRAVEL":   ["Travel Itinerary", "Cancellation Proof", "Medical Report", "Travel Insurance Card"],
    "ACCIDENT": ["Police FIR", "Hospital Report", "Accident Photos", "Witness Statement"],
}

SAMPLE_DATA = {
    "APPROVED": {
        "claim_id": "CLM-AUTO-APPROVE-001",
        "customer_name": "Priya Sharma",
        "policy_number": "POL-001",
        "claim_type": "HEALTH",
        "claim_amount": 45000.0,
        "incident_date": str(date.today() - timedelta(days=10)),
        "description": "Hospitalization due to acute appendicitis requiring emergency surgery and post-operative care.",
        "documents": ["Hospital Report", "Medical Bills", "Discharge Summary", "Doctor Prescription"],
    },
    "REJECTED": {
        "claim_id": "CLM-REJECT-001",
        "customer_name": "Ramesh Gupta",
        "policy_number": "POL-003",
        "claim_type": "PROPERTY",
        "claim_amount": 180000.0,
        "incident_date": str(date.today() - timedelta(days=5)),
        "description": "Property damage due to flood water entering the ground floor of the house causing damage to furniture.",
        "documents": ["Police FIR", "Property Damage Photos"],
    },
    "MANUAL_REVIEW": {
        "claim_id": "CLM-REVIEW-001",
        "customer_name": "Arjun Mehta",
        "policy_number": "POL-FRAUD-01",
        "claim_type": "HEALTH",
        "claim_amount": 95000.0,
        "incident_date": str(date.today() - timedelta(days=200)),
        "description": "Emergency hospitalization due to sudden cardiac arrest. Total loss of consciousness reported. Cash only treatment at private clinic.",
        "documents": ["Hospital Report"],
    },
}


def render():
    st.title("📋 Insurance Claim Submission Portal")
    st.markdown("Submit your insurance claim below. All fields marked with * are mandatory.")

    col_main, col_sample = st.columns([3, 1])

    with col_sample:
        st.markdown("### 🧪 Load Sample Data")
        st.info("Load pre-configured test cases to see different outcomes.")
        if st.button("✅ Approved Scenario", use_container_width=True):
            st.session_state.sample = "APPROVED"
            st.rerun()
        if st.button("❌ Rejected Scenario", use_container_width=True):
            st.session_state.sample = "REJECTED"
            st.rerun()
        if st.button("👤 Manual Review Scenario", use_container_width=True):
            st.session_state.sample = "MANUAL_REVIEW"
            st.rerun()
        if st.button("🔄 Clear Form", use_container_width=True):
            st.session_state.sample = None
            st.rerun()

        st.markdown("---")
        st.markdown("**Valid Policy Numbers:**")
        st.code("""POL-001 → HEALTH (Active)
POL-002 → MOTOR  (Active)
POL-003 → PROPERTY (Expired)
POL-004 → LIFE   (Active)
POL-005 → TRAVEL (Active)
POL-006 → HEALTH (Lapsed)
POL-007 → ACCIDENT (Active)
POL-008 → MOTOR  (Active)
POL-FRAUD-01 → HEALTH""")

    sample = st.session_state.get("sample")
    s = SAMPLE_DATA.get(sample, {}) if sample else {}

    with col_main:
        with st.form("claim_submission_form", clear_on_submit=False):
            st.markdown("### 👤 Customer & Policy Information")
            c1, c2, c3 = st.columns(3)
            claim_id = c1.text_input("Claim ID *", value=s.get("claim_id", ""), placeholder="CLM-2024-001")
            customer_name = c2.text_input("Customer Name *", value=s.get("customer_name", ""), placeholder="Full Name")
            policy_number = c3.text_input("Policy Number *", value=s.get("policy_number", ""), placeholder="POL-001")

            st.markdown("### 📄 Claim Details")
            c4, c5, c6 = st.columns(3)
            claim_type = c4.selectbox("Claim Type *", CLAIM_TYPES,
                                       index=CLAIM_TYPES.index(s["claim_type"]) if s.get("claim_type") else 0)
            claim_amount = c5.number_input("Claim Amount (₹) *", min_value=0.0,
                                            value=float(s.get("claim_amount", 0.0)), step=1000.0)
            incident_date = c6.date_input("Incident Date *",
                                           value=date.fromisoformat(s["incident_date"]) if s.get("incident_date") else date.today() - timedelta(days=7),
                                           max_value=date.today())

            description = st.text_area("Incident Description * (minimum 20 characters)",
                                        value=s.get("description", ""),
                                        height=120,
                                        placeholder="Describe the incident in detail...")

            st.markdown("### 📎 Document Upload")
            available_docs = DOCUMENT_OPTIONS.get(claim_type, [])
            preselected = s.get("documents", []) if s else []
            selected_docs = st.multiselect(
                f"Select uploaded documents for {claim_type} claim",
                options=available_docs,
                default=[d for d in preselected if d in available_docs]
            )

            st.markdown("---")
            submitted = st.form_submit_button("🚀 Submit Claim & Run AI Analysis", use_container_width=True,
                                               type="primary")

        if submitted:
            errors = []
            if not claim_id.strip():
                errors.append("Claim ID is required")
            if not customer_name.strip():
                errors.append("Customer name is required")
            if not policy_number.strip():
                errors.append("Policy number is required")
            if claim_amount <= 0:
                errors.append("Claim amount must be greater than 0")
            if len(description.strip()) < 20:
                errors.append("Description must be at least 20 characters")
            if claim_id in st.session_state.claims_store:
                errors.append(f"Claim ID '{claim_id}' already exists")

            if errors:
                for e in errors:
                    st.error(f"❌ {e}")
            else:
                with st.spinner("🤖 Running LangGraph Multi-Agent Pipeline..."):
                    claim_input = {
                        "claim_id": claim_id.strip(),
                        "customer_name": customer_name.strip(),
                        "policy_number": policy_number.strip(),
                        "claim_type": claim_type,
                        "claim_amount": claim_amount,
                        "incident_date": str(incident_date),
                        "description": description.strip(),
                        "documents_uploaded": selected_docs,
                    }
                    result = run_claim_workflow(claim_input)
                    st.session_state.claims_store[claim_id.strip()] = result
                    st.session_state.current_claim = claim_id.strip()

                final = result.get("final_decision", "")
                if final == "APPROVED":
                    st.success(f"✅ Claim **{claim_id}** has been **APPROVED** automatically!")
                elif final == "REJECTED":
                    st.error(f"❌ Claim **{claim_id}** has been **REJECTED**.")
                    st.warning(f"Reason: {result.get('recommendation_reason', '')}")
                elif final == "PENDING_REVIEW":
                    st.warning(f"👤 Claim **{claim_id}** routed to **Manual Review Queue**.")
                    st.info(f"Reason: {result.get('recommendation_reason', '')}")

                st.markdown("---")
                st.markdown("### 📊 Quick Summary")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Validation", result.get("validation_status", "N/A"))
                m2.metric("Fraud Score", f"{result.get('fraud_score', 0)}/100")
                m3.metric("Risk Score", f"{result.get('risk_score', 0)}/100")
                m4.metric("Decision", result.get("final_decision", "N/A"))

                st.info("👉 Go to **Agent Dashboard** to see full node-by-node analysis.")
