"""
Intelligent Insurance Claim Processing System
Streamlit Multi-Page Application
"""

import streamlit as st

st.set_page_config(
    page_title="Insurance Claim Processing System",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Shared session state store ──────────────────────────────────────────────
if "claims_store" not in st.session_state:
    st.session_state.claims_store = {}   # claim_id -> ClaimState dict

if "current_claim" not in st.session_state:
    st.session_state.current_claim = None

# ── Sidebar navigation ──────────────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/color/96/insurance.png", width=80)
st.sidebar.title("🛡️ BFSI Claim System")
st.sidebar.markdown("**Multi-Agent AI Platform**")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    ["📋 Submit Claim", "🤖 Agent Dashboard", "👤 Manual Review Queue", "📜 Audit Trail"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.markdown("**LangGraph Architecture**")
st.sidebar.markdown("""
```
START
  ↓
Claim Validation
  ↓ (conditional)
Policy Verification
  ↓ (conditional)
Document Verification
  ↓
Fraud Detection
  ↓
Risk Assessment
  ↓
Recommendation
  ↓ (conditional)
Human Review ← HITL
  ↓
END
```
""")

# ── Route to pages ──────────────────────────────────────────────────────────
if page == "📋 Submit Claim":
    from pages import page_submit
    page_submit.render()
elif page == "🤖 Agent Dashboard":
    from pages import page_dashboard
    page_dashboard.render()
elif page == "👤 Manual Review Queue":
    from pages import page_review
    page_review.render()
elif page == "📜 Audit Trail":
    from pages import page_audit
    page_audit.render()
