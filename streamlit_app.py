"""Streamlit app for the pediatric clinic AI agent workflow production demo."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from clinic_agents import process_message
from utils import calculate_metrics, make_audit_entry, risk_badge


st.set_page_config(
    page_title="Pediatric Clinic AI Agent Workflow",
    page_icon="🏥",
    layout="wide",
)


if "audit_log" not in st.session_state:
    st.session_state.audit_log = []


st.title("🏥 Pediatric Clinic AI Agent Workflow: Production Demo")
st.caption(
    "Proof of concept only. This tool does not diagnose, treat, or replace clinical judgment. "
    "Moderate and high-risk messages require human review."
)

with st.sidebar:
    st.header("Demo Controls")
    patient_id = st.text_input("Patient ID (simulated)", value="PED-12345")

    sample = st.selectbox(
        "Try a sample message",
        [
            "",
            "I need a refill for my child's ADHD medication.",
            "Can I schedule a sick visit for tomorrow?",
            "Can someone explain my child's lab results?",
            "My child has trouble breathing and is wheezing.",
            "My 2 month old infant has a fever.",
            "My child has fever and vomiting all night.",
            "My child developed a rash after medication.",
            "My child had a seizure this morning.",
            "My child has diarrhea and no wet diapers today.",
        ],
    )

    if st.button("Clear audit log"):
        st.session_state.audit_log = []
        st.rerun()


col_left, col_right = st.columns([1.05, 1])

with col_left:
    st.subheader("1. Incoming Patient Portal Message")
    message = st.text_area(
        "Message",
        value=sample,
        height=160,
        placeholder="Example: My child has trouble breathing and is wheezing.",
    )

    run_clicked = st.button("Run multi-agent triage", type="primary")

    st.markdown("### Workflow")
    st.info("Intake → Classification → Risk Scoring → Routing → Response Drafting → EHR Payload → Audit Log → Metrics")

with col_right:
    st.subheader("2. Triage Output")

    if run_clicked:
        if not message.strip():
            st.warning("Please enter a patient message first.")
        else:
            result = process_message(patient_id=patient_id, message=message)
            st.session_state.audit_log.append(make_audit_entry(result))

            st.markdown(f"### {risk_badge(result.risk_level)}")

            c1, c2 = st.columns(2)
            with c1:
                st.metric("Classification", result.classification)
                st.metric("Risk level", result.risk_level)
            with c2:
                st.metric("Assigned role", result.assigned_role)
                st.metric("Human review", "Yes" if result.human_review_required else "No")

            st.markdown("#### Why this classification?")
            st.write(result.decision_explanation)

            st.markdown("#### Draft response / action")
            if result.auto_send_allowed:
                st.success(result.draft_response)
            else:
                st.warning(result.draft_response)

            st.markdown("#### Simulated EHR/API payload")
            st.json(result.ehr_payload)
    else:
        st.write("Run the triage workflow to see results here.")


st.divider()
st.subheader("3. Metrics Dashboard")
metrics = calculate_metrics(st.session_state.audit_log)

m1, m2, m3, m4, m5, m6 = st.columns(6)
m1.metric("Total", metrics["total_messages_processed"])
m2.metric("Low", metrics["low_risk_messages"])
m3.metric("Moderate", metrics["moderate_risk_messages"])
m4.metric("High", metrics["high_risk_messages"])
m5.metric("Minutes saved", metrics["estimated_admin_minutes_saved"])
m6.metric("Review %", f'{metrics["percent_requiring_human_review"]}%')

if st.session_state.audit_log:
    st.markdown("#### Audit Log")
    audit_df = pd.DataFrame(st.session_state.audit_log)
    st.dataframe(audit_df, use_container_width=True)
else:
    st.caption("Audit log will appear after messages are processed.")

st.divider()
st.subheader("4. Production Readiness Notes")
st.markdown(
    """
- This demo simulates how a real system could send structured data to an EHR or patient portal API.
- A production version would require authentication, encryption, HIPAA-compliant infrastructure, role-based access, and formal clinical validation.
- The prototype is designed as decision support only. It should not be used as a diagnostic or independent clinical decision-making tool.
"""
)
