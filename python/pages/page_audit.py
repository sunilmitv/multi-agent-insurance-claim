"""
Page 4 - Claim History & Audit Trail
"""

import streamlit as st
from datetime import datetime


def _status_badge(status: str) -> str:
    mapping = {
        "APPROVED": "🟢 APPROVED",
        "REJECTED": "🔴 REJECTED",
        "PENDING_REVIEW": "🟡 PENDING REVIEW",
        "PENDING_DOCUMENTS": "🟠 PENDING DOCUMENTS",
    }
    return mapping.get(str(status).upper(), f"⚪ {status}")


def render():
    st.title("📜 Claim History & Audit Trail")
    st.markdown("Complete history of all processed claims with node-level outputs and decision trail.")

    store = st.session_state.claims_store

    if not store:
        st.info("No claims processed yet. Submit a claim on the **Submit Claim** page.")
        return

    # ── Summary Metrics ─────────────────────────────────────────────────────
    total = len(store)
    approved = sum(1 for c in store.values() if c.get("final_decision") == "APPROVED")
    rejected = sum(1 for c in store.values() if c.get("final_decision") == "REJECTED")
    pending = sum(1 for c in store.values() if c.get("final_decision") in ("PENDING_REVIEW", "PENDING_DOCUMENTS"))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Claims", total)
    m2.metric("Approved", approved, delta=f"{int(approved/total*100) if total else 0}%")
    m3.metric("Rejected", rejected, delta=f"{int(rejected/total*100) if total else 0}%")
    m4.metric("Pending Review", pending)

    st.markdown("---")

    # ── Filter ──────────────────────────────────────────────────────────────
    filter_col, search_col = st.columns([2, 2])
    decision_filter = filter_col.selectbox(
        "Filter by Decision",
        ["ALL", "APPROVED", "REJECTED", "PENDING_REVIEW", "PENDING_DOCUMENTS"]
    )
    search_term = search_col.text_input("Search by Claim ID or Customer Name", placeholder="Search...")

    filtered = {
        cid: c for cid, c in store.items()
        if (decision_filter == "ALL" or c.get("final_decision") == decision_filter)
        and (not search_term or
             search_term.lower() in cid.lower() or
             search_term.lower() in str(c.get("customer_name", "")).lower())
    }

    st.markdown(f"**Showing {len(filtered)} of {total} claims**")
    st.markdown("---")

    # ── Claim Table ─────────────────────────────────────────────────────────
    if filtered:
        table_data = []
        for cid, c in filtered.items():
            table_data.append({
                "Claim ID": cid,
                "Customer": c.get("customer_name", ""),
                "Type": c.get("claim_type", ""),
                "Amount (₹)": f"{float(c.get('claim_amount', 0)):,.0f}",
                "Fraud Score": f"{c.get('fraud_score', 0)}/100",
                "Risk Score": f"{c.get('risk_score', 0)}/100",
                "Risk Level": c.get("risk_level", "N/A"),
                "AI Recommendation": c.get("recommendation", "N/A"),
                "Reviewer Decision": c.get("reviewer_decision") or "—",
                "Final Decision": _status_badge(c.get("final_decision", "")),
            })
        st.dataframe(table_data, use_container_width=True)

    st.markdown("---")

    # ── Detailed Audit per Claim ─────────────────────────────────────────────
    st.markdown("## 🔍 Detailed Claim Audit")
    for cid, claim in filtered.items():
        final = claim.get("final_decision", "")
        icon = "✅" if final == "APPROVED" else "❌" if final == "REJECTED" else "🟡"

        with st.expander(f"{icon} {cid} — {claim.get('customer_name')} — {_status_badge(final)}"):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### 📋 Claim Summary")
                st.markdown(f"**Customer:** {claim.get('customer_name')}")
                st.markdown(f"**Policy Number:** {claim.get('policy_number')}")
                st.markdown(f"**Claim Type:** {claim.get('claim_type')}")
                st.markdown(f"**Claim Amount:** ₹{float(claim.get('claim_amount', 0)):,.0f}")
                st.markdown(f"**Incident Date:** {claim.get('incident_date')}")
                st.markdown(f"**Policy Status:** {claim.get('policy_status', 'N/A')}")
                st.markdown(f"**Coverage (₹):** {float(claim.get('coverage_amount', 0)):,.0f}")
                st.markdown(f"**Eligible:** {'✅ Yes' if claim.get('policy_eligible') else '❌ No'}")

            with col2:
                st.markdown("#### 🤖 Agent Outputs")
                st.markdown(f"**Validation:** {claim.get('validation_status', 'N/A')}")
                st.markdown(f"**Document Status:** {claim.get('document_status', 'N/A')}")

                fraud_score = claim.get("fraud_score", 0)
                st.markdown(f"**Fraud Score:** {fraud_score}/100 "
                            f"({'🔴 High' if fraud_score > 60 else '🟠 Medium' if fraud_score > 30 else '🟢 Low'})")

                risk_score = claim.get("risk_score", 0)
                risk_level = claim.get("risk_level", "N/A")
                st.markdown(f"**Risk Score:** {risk_score}/100 ({risk_level})")

                st.markdown(f"**AI Recommendation:** {claim.get('recommendation', 'N/A')}")
                if claim.get("reviewer_decision"):
                    st.markdown(f"**Reviewer Decision:** {claim.get('reviewer_decision')}")
                    st.markdown(f"**Reviewer Comments:** {claim.get('reviewer_comments') or 'N/A'}")
                st.markdown(f"**Final Decision:** {_status_badge(final)}")

            # Graph Path
            graph_path = claim.get("graph_path") or []
            if graph_path:
                st.markdown("#### 🗺️ Graph Execution Path")
                st.markdown(" → ".join([f"`{p}`" for p in graph_path]))

            # Fraud Indicators
            fraud_indicators = claim.get("fraud_indicators") or []
            if fraud_indicators:
                st.markdown("#### ⚠️ Fraud Indicators")
                for ind in fraud_indicators:
                    st.warning(ind)

            # Missing Documents
            missing = claim.get("missing_documents") or []
            if missing:
                st.markdown("#### 📎 Missing Documents")
                for doc in missing:
                    st.error(f"❌ {doc}")

            # Recommendation Reason
            if claim.get("recommendation_reason"):
                st.markdown("#### 💡 AI Recommendation Reason")
                st.info(claim.get("recommendation_reason"))

            # Full Audit Log
            audit_log = claim.get("audit_log") or []
            if audit_log:
                st.markdown("#### 📝 Full Audit Log")
                st.code("\n".join(audit_log), language="text")
