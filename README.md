# 🛡️ Intelligent Insurance Claim Processing System
## Multi-Agent BFSI Case Study | LangGraph + StateGraph + Streamlit + Spring Boot

---

## 📐 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    STREAMLIT UI (4 Pages)                       │
│  Page 1: Claim Submission  │  Page 2: Agent Dashboard          │
│  Page 3: Manual Review     │  Page 4: Audit Trail               │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│              LangGraph StateGraph Workflow                      │
│                                                                 │
│  START                                                          │
│    │                                                            │
│    ▼                                                            │
│  [1] Claim Validation Node                                      │
│    │                                                            │
│    ├──(FAIL)──► [6] Recommendation Node ──► REJECTED ──► END   │
│    │                                                            │
│    ▼ (PASS)                                                     │
│  [2] Policy Verification Node                                   │
│    │                                                            │
│    ├──(NOT ELIGIBLE)──► [6] Recommendation ──► REJECTED ──► END│
│    │                                                            │
│    ▼ (ELIGIBLE)                                                 │
│  [3] Document Verification Node                                 │
│    │                                                            │
│    ▼                                                            │
│  [4] Fraud Detection Node                                       │
│    │                                                            │
│    ▼                                                            │
│  [5] Risk Assessment Node                                       │
│    │                                                            │
│    ▼                                                            │
│  [6] Recommendation Node                                        │
│    │                                                            │
│    ├──(APPROVED / REJECTED)──► END                              │
│    │                                                            │
│    └──(MANUAL_REVIEW)──► [7] Human Review Node ──► END         │
│                                   │ (HITL via Streamlit)        │
└───────────────────────────────────┼─────────────────────────────┘
                                    │
                      ┌─────────────▼────────────┐
                      │   SPRING BOOT REST API    │
                      │  (Persistent Store /H2)  │
                      │  POST /api/claims/submit  │
                      │  POST /api/claims/review  │
                      │  GET  /api/claims/{id}    │
                      │  GET  /api/claims         │
                      └──────────────────────────┘
```

---

## 🗃️ LangGraph State Fields

| Field | Purpose |
|---|---|
| `claim_id`, `customer_name`, `policy_number` | Basic identification |
| `claim_type`, `claim_amount`, `incident_date`, `description` | Claim details |
| `documents_uploaded`, `missing_documents` | Document verification output |
| `validation_status`, `validation_reason` | Node 1 output |
| `policy_status`, `coverage_amount`, `policy_eligible` | Node 2 output |
| `fraud_score`, `fraud_indicators` | Node 4 output |
| `risk_score`, `risk_level` | Node 5 output |
| `recommendation`, `recommendation_reason` | Node 6 output |
| `reviewer_decision`, `reviewer_comments` | HITL Node 7 output |
| `final_decision`, `audit_log`, `graph_path` | Final state & traceability |

---

## 🔀 Conditional Routing Logic

| Condition | Outcome |
|---|---|
| Validation FAIL | → Recommendation → REJECTED |
| Policy NOT Eligible | → Recommendation → REJECTED |
| Missing mandatory documents | → Human Review |
| Fraud Score > 60 | → Human Review |
| Risk Score < 40 | → APPROVED (auto) |
| Risk Score 40–70 | → Human Review |
| Risk Score > 70 | → Human Review |

---

## 🚀 Setup & Run

### Prerequisites
- Python 3.10+
- Java 17+
- Maven 3.8+

---

### 🐍 Python / Streamlit Setup

```bash
cd python
pip install -r requirements.txt
streamlit run app.py
```

Streamlit UI will be available at: **http://localhost:8501**

---

### ☕ Spring Boot Backend Setup

```bash
# From project root
mvn clean spring-boot:run
```

Spring Boot API will be available at: **http://localhost:8080**

H2 Console: **http://localhost:8080/h2-console**
- JDBC URL: `jdbc:h2:mem:claimdb`
- Username: `sa` | Password: *(empty)*

---

## 📡 Spring Boot REST API Endpoints

| Method | URL | Description |
|---|---|---|
| POST | `/api/claims/submit` | Submit a new claim & run LangGraph workflow |
| POST | `/api/claims/review` | Submit human reviewer decision |
| GET | `/api/claims/{claimId}` | Get claim by ID |
| GET | `/api/claims` | Get all claims |
| GET | `/api/claims/queue/manual-review` | Get pending manual review queue |
| GET | `/api/claims/by-decision/{decision}` | Filter claims by final decision |
| GET | `/api/claims/health` | Health check |

---

## 🧪 Sample Test Cases

Located in `python/sample_data/test_cases.json`:

| Scenario | Policy | Claim Type | Expected |
|---|---|---|---|
| Low risk health claim | POL-001 | HEALTH | ✅ APPROVED |
| Low risk motor claim | POL-002 | MOTOR | ✅ APPROVED |
| Expired policy | POL-003 | PROPERTY | ❌ REJECTED |
| Validation failure | POL-001 | HEALTH | ❌ REJECTED |
| Claim type mismatch | POL-001 | MOTOR | ❌ REJECTED |
| High fraud score | POL-FRAUD-01 | HEALTH | 👤 MANUAL_REVIEW |
| Missing documents | POL-004 | LIFE | 👤 MANUAL_REVIEW |
| Borderline risk | POL-007 | ACCIDENT | 👤 MANUAL_REVIEW |

### Valid Policy Numbers

| Policy | Status | Coverage | Type |
|---|---|---|---|
| POL-001 | ACTIVE | ₹5,00,000 | HEALTH |
| POL-002 | ACTIVE | ₹2,00,000 | MOTOR |
| POL-003 | EXPIRED | ₹3,00,000 | PROPERTY |
| POL-004 | ACTIVE | ₹10,00,000 | LIFE |
| POL-005 | ACTIVE | ₹1,50,000 | TRAVEL |
| POL-006 | LAPSED | ₹4,00,000 | HEALTH |
| POL-007 | ACTIVE | ₹7,50,000 | ACCIDENT |
| POL-008 | ACTIVE | ₹2,50,000 | MOTOR |
| POL-FRAUD-01 | ACTIVE | ₹1,00,000 | HEALTH |

---

## 📁 Project Structure

```
Multi-Agent/
│
├── pom.xml                                  # Spring Boot Maven config
├── README.md
│
├── src/main/java/com/bfsi/claim/
│   ├── InsuranceClaimApplication.java       # Spring Boot entry point
│   ├── controller/ClaimController.java      # REST API endpoints
│   ├── service/ClaimService.java            # Business service
│   ├── workflow/ClaimWorkflowOrchestrator.java  # Spring-side workflow
│   ├── agent/
│   │   ├── ClaimValidationAgent.java        # Node 1
│   │   ├── PolicyVerificationAgent.java     # Node 2
│   │   ├── DocumentVerificationAgent.java   # Node 3
│   │   ├── FraudDetectionAgent.java         # Node 4
│   │   ├── RiskAssessmentAgent.java         # Node 5
│   │   ├── RecommendationAgent.java         # Node 6
│   │   └── HumanReviewAgent.java            # Node 7 (HITL)
│   ├── model/ClaimRequest.java              # JPA Entity
│   ├── dto/
│   │   ├── ClaimSubmissionDTO.java
│   │   ├── ReviewDecisionDTO.java
│   │   └── ClaimStateDTO.java
│   └── repository/ClaimRepository.java
│
├── src/main/resources/
│   └── application.properties
│
└── python/
    ├── app.py                               # Streamlit entry point
    ├── requirements.txt
    ├── agents/
    │   ├── __init__.py
    │   └── claim_graph.py                   # LangGraph StateGraph workflow
    ├── pages/
    │   ├── __init__.py
    │   ├── page_submit.py                   # Page 1: Claim Submission
    │   ├── page_dashboard.py                # Page 2: Agent Dashboard
    │   ├── page_review.py                   # Page 3: Manual Review Queue
    │   └── page_audit.py                    # Page 4: Audit Trail
    └── sample_data/
        └── test_cases.json
```

---

## 🎯 Evaluation Criteria Coverage

| Area | Implementation |
|---|---|
| **LangGraph Design** | StateGraph with 7 nodes, conditional edges after validation, policy, and recommendation nodes |
| **Multi-Agent Thinking** | Each node is an independent agent with dedicated responsibility and output fields |
| **Streamlit UI** | 4-page app: submission, agent dashboard, manual review queue, audit trail |
| **HITL Flow** | Human review queue page with APPROVED / REJECTED / REQUEST_DOCUMENTS actions |
| **Explainability** | Per-node status badges, fraud indicators list, risk score breakdown, recommendation reason |
| **Code Quality** | Spring Boot + Python separation, typed state, clean agent boundaries |
