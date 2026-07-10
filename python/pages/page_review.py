"""
Page 3 - Manual Review Queue (Human-In-The-Loop)
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.claim_graph import apply_human_review


def _badge(label: str, level: str = "info") -> str:
    colors = {"success": "🟢", "danger": "🔴", "warning": "🟡", "info": "🔵"}
    return f"{colors.get(level, '⚪')} **{label}**"


def render():
    st.title("👤 Manual Review Queue")
    st.markdown("Claims requiring human officer review are listed below.")

    store = st.session_state.claims_store
    pending = {cid: c for cid, c in store.items()
               if c.get("final_decision") in ("PENDING_REVIEW", "PENDING_DOCUMENTS")}

    if not pending:
        st.success("✅ No claims pending manual review.")
        st.info("All claims have been processed or are awaiting submission.")
        return

    st.metric("Claims Pending Review", len(pending))
    st.markdown("---")

    for claim_id, claim in pending.items():
        with st.expander(
            f"🔖 Claim: {claim_id} | Customer: {claim.get('customer_name')} | "
            f"Amount: ₹{float(claim.get('claim_amount', 0)):,.0f} | "
            f"Risk: {claim.get('risk_level', 'N/A')} | Fraud Score: {claim.get('fraud_score', 0)}/100",
            expanded=True
        ):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### 📋 Claim Details")
                st.markdown(f"**Claim ID:** {claim.get('claim_id')}")
                st.markdown(f"**Customer:** {claim.get('customer_name')}")
                st.markdown(f"**Policy Number:** {claim.get('policy_number')}")
                st.markdown(f"**Claim Type:** {claim.get('claim_type')}")
                st.markdown(f"**Claim Amount:** ₹{float(claim.get('claim_amount', 0)):,.0f}")
                st.markdown(f"**Incident Date:** {claim.get('incident_date')}")
                st.markdown(f"**Coverage (₹):** {float(claim.get('coverage_amount', 0)):,.0f}")
                st.markdown("---")
                st.markdown("#### 📄 Description")
                st.info(claim.get("description", "N/A"))

            with col2:
                st.markdown("#### 🤖 AI Analysis Summary")

                risk_score = claim.get("risk_score", 0)
                fraud_score = claim.get("fraud_score", 0)
                risk_level = claim.get("risk_level", "N/A")

                m1, m2 = st.columns(2)
                m1.metric("Risk Score", f"{risk_score}/100",
                          delta=f"{risk_level}",
                          delta_color="inverse" if risk_level == "HIGH" else "normal")
                m2.metric("Fraud Score", f"{fraud_score}/100",
                          delta="High Risk" if fraud_score > 60 else "Acceptable",
                          delta_color="inverse" if fraud_score > 60 else "normal")

                st.markdown("**Fraud Indicators:**")
                fraud_indicators = claim.get("fraud_indicators") or []
                if fraud_indicators:
                    for ind in fraud_indicators:
                        st.warning(f"⚠️ {ind}")
                else:
                    st.success("✅ No fraud indicators")

                st.markdown("**Missing Documents:**")
                missing = claim.get("missing_documents") or []
                if missing:
                    for doc in missing:
                        st.error(f"❌ {doc}")
                else:
                    st.success("✅ All documents present")

                st.markdown("**AI Recommendation:**")
                rec = claim.get("recommendation", "N/A")
                rec_reason = claim.get("recommendation_reason", "N/A")
                if rec == "MANUAL_REVIEW":
                    st.warning(f"👤 {rec}")
                elif rec == "APPROVED":
                    st.success(f"✅ {rec}")
                else:
                    st.error(f"❌ {rec}")
                st.caption(rec_reason)

            st.markdown("---")
            st.markdown("#### ✍️ Officer Decision")

            doc_opts = claim.get("documents_uploaded") or []
            missing_docs = claim.get("missing_documents") or []

            with st.form(f"review_form_{claim_id}"):
                decision = st.radio(
                    "Select Your Decision:",
                    ["APPROVED", "REJECTED", "REQUEST_DOCUMENTS"],
                    horizontal=True,
                    key=f"dec_{claim_id}"
                )
                comments = st.text_area(
                    "Reviewer Comments (required for REJECTED / REQUEST_DOCUMENTS):",
                    placeholder="Enter your assessment and reasoning here...",
                    height=100,
                    key=f"cmt_{claim_id}"
                )

                if decision == "REQUEST_DOCUMENTS" and missing_docs:
                    st.info(f"Documents to request: {', '.join(missing_docs)}")

                submitted = st.form_submit_button(
                    f"✅ Submit Decision — {decision}", type="primary", use_container_width=True
                )

                if submitted:
                    if decision in ("REJECTED", "REQUEST_DOCUMENTS") and not comments.strip():
                        st.error("Please provide comments when rejecting or requesting documents.")
                    else:
                        try:
                            updated = apply_human_review(claim, decision, comments.strip())
                            st.session_state.claims_store[claim_id] = updated
                            st.session_state.current_claim = claim_id
                            final = updated.get("final_decision", "")
                            if final == "APPROVED":
                                st.success(f"✅ Claim {claim_id} has been **APPROVED** by officer.")
                            elif final == "REJECTED":
                                st.error(f"❌ Claim {claim_id} has been **REJECTED** by officer.")
                            elif final == "PENDING_DOCUMENTS":
                                st.warning(f"📄 Claim {claim_id} — Additional documents requested.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
