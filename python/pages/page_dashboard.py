"""
Page 2 - LangGraph Agent Dashboard
"""

import streamlit as st


def _badge(status: str) -> str:
    colors = {
        "PASS": "🟢", "FAIL": "🔴", "APPROVED": "🟢", "REJECTED": "🔴",
        "MANUAL_REVIEW": "🟡", "PENDING_REVIEW": "🟡", "COMPLETE": "🟢",
        "PARTIAL": "🟠", "INCOMPLETE": "🔴", "LOW": "🟢", "MEDIUM": "🟠",
        "HIGH": "🔴", "LOW_RISK": "🟢", "MEDIUM_RISK": "🟠", "HIGH_RISK": "🔴",
        "ACTIVE": "🟢", "EXPIRED": "🔴", "LAPSED": "🔴", "NOT_FOUND": "🔴",
        "PENDING_DOCUMENTS": "🟡",
    }
    icon = colors.get(str(status).upper(), "⚪")
    return f"{icon} **{status}**"


def _node_card(title: str, icon: str, status: str, content: dict):
    status_upper = str(status).upper()
    color = ("#d4edda" if status_upper in ("PASS", "APPROVED", "COMPLETE", "ACTIVE")
             else "#f8d7da" if status_upper in ("FAIL", "REJECTED", "INCOMPLETE", "EXPIRED", "LAPSED", "NOT_FOUND")
             else "#fff3cd")
    with st.container():
        st.markdown(f"""
        <div style="border:1px solid #dee2e6; border-radius:10px; padding:16px;
                    background:{color}; margin-bottom:12px;">
            <h4 style="margin:0 0 8px 0;">{icon} {title}</h4>
        </div>
        """, unsafe_allow_html=True)
        c1, c2 = st.columns([1, 3])
        c1.markdown(f"**Status:** {_badge(status)}")
        for k, v in content.items():
            if v is not None and v != "" and v != [] and v != 0:
                c2.markdown(f"**{k}:** {v}")


def render():
    st.title("🤖 LangGraph Agent Dashboard")
    st.markdown("Real-time view of each agent node's output in the claim processing pipeline.")

    if not st.session_state.claims_store:
        st.info("No claims processed yet. Submit a claim on the **Submit Claim** page first.")
        return

    claim_ids = list(st.session_state.claims_store.keys())
    selected = st.selectbox("Select Claim to Inspect", claim_ids,
                             index=claim_ids.index(st.session_state.current_claim)
                             if st.session_state.current_claim in claim_ids else 0)

    claim = st.session_state.claims_store[selected]

    # Header metrics
    st.markdown("---")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Claim ID", claim.get("claim_id", ""))
    m2.metric("Customer", claim.get("customer_name", ""))
    m3.metric("Amount (₹)", f"{float(claim.get('claim_amount', 0)):,.0f}")
    m4.metric("Fraud Score", f"{claim.get('fraud_score', 0)}/100")
    m5.metric("Risk Score", f"{claim.get('risk_score', 0)}/100")

    # Graph path
    graph_path = claim.get("graph_path") or []
    if graph_path:
        st.markdown("### 🗺️ Graph Execution Path")
        path_display = " → ".join([f"`{p}`" for p in graph_path])
        st.markdown(path_display)

    st.markdown("---")

    # Final decision banner
    final = claim.get("final_decision", "")
    if final == "APPROVED":
        st.success(f"## ✅ FINAL DECISION: APPROVED")
    elif final == "REJECTED":
        st.error(f"## ❌ FINAL DECISION: REJECTED")
    elif final in ("PENDING_REVIEW", "PENDING_DOCUMENTS"):
        st.warning(f"## 👤 FINAL DECISION: {final} — Awaiting Human Review")
    else:
        st.info(f"## ℹ️ FINAL DECISION: {final}")

    st.markdown("---")
    st.markdown("## 🔍 Node-by-Node Analysis")

    # ── Node 1: Claim Validation ──────────────────────────────────────────
    with st.expander("🔎 Node 1 — Claim Validation", expanded=True):
        val_status = claim.get("validation_status", "N/A")
        _node_card("Claim Validation", "🔎", val_status, {
            "Reason": claim.get("validation_reason", "Not executed"),
            "Claim Type": claim.get("claim_type"),
            "Amount (₹)": f"{float(claim.get('claim_amount', 0)):,.0f}",
            "Incident Date": claim.get("incident_date"),
        })

    # ── Node 2: Policy Verification ──────────────────────────────────────
    if claim.get("policy_status"):
        with st.expander("📜 Node 2 — Policy Verification", expanded=True):
            p_eligible = claim.get("policy_eligible", False)
            _node_card("Policy Verification", "📜", "PASS" if p_eligible else "FAIL", {
                "Policy Number": claim.get("policy_number"),
                "Policy Status": claim.get("policy_status"),
                "Coverage (₹)": f"{float(claim.get('coverage_amount', 0)):,.0f}",
                "Eligible": "Yes" if p_eligible else "No",
                "Reason": claim.get("coverage_reason"),
            })

    # ── Node 3: Document Verification ────────────────────────────────────
    if claim.get("document_status"):
        with st.expander("📎 Node 3 — Document Verification", expanded=True):
            doc_status = claim.get("document_status", "N/A")
            uploaded = claim.get("documents_uploaded") or []
            missing = claim.get("missing_documents") or []
            _node_card("Document Verification", "📎", doc_status, {
                "Status": doc_status,
                "Uploaded": ", ".join(uploaded) if uploaded else "None",
                "Missing": ", ".join(missing) if missing else "None",
            })
            if missing:
                st.warning(f"⚠️ Missing: {', '.join(missing)}")

    # ── Node 4: Fraud Detection ───────────────────────────────────────────
    if claim.get("fraud_score") is not None and claim.get("fraud_score", 0) >= 0 and claim.get("policy_status"):
        with st.expander("🔍 Node 4 — Fraud Detection", expanded=True):
            fraud_score = claim.get("fraud_score", 0)
            fraud_level = "HIGH_RISK" if fraud_score > 60 else "MEDIUM_RISK" if fraud_score > 30 else "LOW_RISK"
            indicators = claim.get("fraud_indicators") or []

            col1, col2 = st.columns([1, 2])
            with col1:
                st.markdown(f"**Fraud Score:** {_badge(fraud_level)}")
                st.progress(fraud_score / 100)
                st.markdown(f"### {fraud_score}/100")
            with col2:
                if indicators:
                    st.markdown("**⚠️ Fraud Indicators:**")
                    for ind in indicators:
                        st.markdown(f"- {ind}")
                else:
                    st.success("✅ No fraud indicators detected.")

    # ── Node 5: Risk Assessment ───────────────────────────────────────────
    if claim.get("risk_score") is not None and claim.get("risk_score", 0) >= 0 and claim.get("policy_status"):
        with st.expander("⚠️ Node 5 — Risk Assessment", expanded=True):
            risk_score = claim.get("risk_score", 0)
            risk_level = claim.get("risk_level", "N/A")
            col1, col2 = st.columns([1, 2])
            with col1:
                st.markdown(f"**Risk Level:** {_badge(risk_level)}")
                color = "normal" if risk_level == "LOW" else "off"
                st.progress(risk_score / 100)
                st.markdown(f"### {risk_score}/100")
            with col2:
                st.markdown(f"**Risk Level:** {risk_level}")
                st.markdown(f"**Claim Type:** {claim.get('claim_type')}")
                st.markdown(f"**Fraud Score:** {claim.get('fraud_score', 0)}/100")
                if claim.get("missing_documents"):
                    st.markdown(f"**Missing Docs:** {len(claim.get('missing_documents', []))}")

    # ── Node 6: Recommendation ────────────────────────────────────────────
    if claim.get("recommendation"):
        with st.expander("💡 Node 6 — AI Recommendation", expanded=True):
            rec = claim.get("recommendation", "N/A")
            _node_card("AI Recommendation Engine", "💡", rec, {
                "Recommendation": rec,
                "Reason": claim.get("recommendation_reason"),
            })

    # ── Node 7: Human Review ──────────────────────────────────────────────
    if claim.get("reviewer_decision"):
        with st.expander("👤 Node 7 — Human Review Decision", expanded=True):
            _node_card("Human Review", "👤", claim.get("reviewer_decision", ""), {
                "Reviewer Decision": claim.get("reviewer_decision"),
                "Reviewer Comments": claim.get("reviewer_comments") or "N/A",
                "Final Decision": claim.get("final_decision"),
            })
