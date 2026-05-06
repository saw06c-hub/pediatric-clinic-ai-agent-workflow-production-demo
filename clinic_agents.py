"""Core agent logic for the pediatric clinic AI workflow demo.

This module intentionally uses lightweight rule-based logic so the prototype is
transparent, easy to explain, and safe for a classroom demonstration. It is not a
clinical decision-making tool.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class TriageResult:
    """Structured result returned after a patient message is processed."""

    patient_id: str
    original_message: str
    cleaned_message: str
    classification: str
    risk_level: str
    assigned_role: str
    human_review_required: bool
    auto_send_allowed: bool
    status: str
    draft_response: str
    decision_explanation: str
    detected_triggers: List[str]
    ehr_payload: dict


LOW = "Low"
MODERATE = "Moderate"
HIGH = "High"


class MessageIntakeAgent:
    """Cleans and standardizes incoming patient portal messages."""

    def clean(self, message: str) -> str:
        return " ".join(message.strip().lower().split())


class ClassificationAgent:
    """Classifies a message into the likely operational request type."""

    def classify(self, cleaned_message: str) -> Tuple[str, List[str]]:
        triggers: List[str] = []

        urgent_terms = [
            "trouble breathing",
            "difficulty breathing",
            "shortness of breath",
            "wheezing",
            "seizure",
            "unresponsive",
            "blue lips",
            "dehydrated",
            "no wet diapers",
            "allergic reaction",
            "rash after medication",
            "swelling lips",
            "swelling face",
        ]
        if any(term in cleaned_message for term in urgent_terms):
            for term in urgent_terms:
                if term in cleaned_message:
                    triggers.append(term)
            return "Urgent clinical concern", triggers

        if any(term in cleaned_message for term in ["refill", "medication", "medicine", "prescription", "adhd meds"]):
            triggers.append("refill/medication language")
            return "Medication refill", triggers

        if any(term in cleaned_message for term in ["appointment", "schedule", "visit", "checkup", "sick visit", "physical"]):
            triggers.append("scheduling language")
            return "Appointment scheduling", triggers

        if any(term in cleaned_message for term in ["lab", "results", "bloodwork", "test results", "x-ray"]):
            triggers.append("lab/result language")
            return "Lab results question", triggers

        triggers.append("no specific category trigger detected")
        return "General / needs review", triggers


class RiskScoringAgent:
    """Assigns risk based on simple safety rules and escalation triggers."""

    def score(self, cleaned_message: str, classification: str) -> Tuple[str, List[str]]:
        risk_triggers: List[str] = []

        high_risk_patterns = {
            "trouble breathing": "respiratory distress language",
            "difficulty breathing": "respiratory distress language",
            "shortness of breath": "respiratory distress language",
            "wheezing": "wheezing/respiratory concern",
            "seizure": "seizure language",
            "unresponsive": "altered responsiveness language",
            "blue lips": "cyanosis language",
            "no wet diapers": "possible dehydration language",
            "dehydrated": "dehydration language",
            "rash after medication": "possible medication reaction",
            "allergic reaction": "allergic reaction language",
            "swelling lips": "possible angioedema language",
            "swelling face": "possible angioedema language",
        }

        for phrase, reason in high_risk_patterns.items():
            if phrase in cleaned_message:
                risk_triggers.append(reason)

        if "fever" in cleaned_message and "vomiting" in cleaned_message:
            risk_triggers.append("combined fever + vomiting pattern")

        infant_terms = ["newborn", "infant", "2 month", "two month", "1 month", "one month", "under 3 months"]
        if "fever" in cleaned_message and any(term in cleaned_message for term in infant_terms):
            risk_triggers.append("fever in young infant pattern")

        if risk_triggers:
            return HIGH, risk_triggers

        moderate_terms = ["fever", "vomiting", "rash", "diarrhea", "pain", "not improving", "worse", "lab results"]
        for term in moderate_terms:
            if term in cleaned_message:
                risk_triggers.append(f"moderate concern keyword: {term}")

        if classification in ["Lab results question", "General / needs review"]:
            risk_triggers.append("requires staff interpretation or clarification")

        if risk_triggers:
            return MODERATE, risk_triggers

        risk_triggers.append("no acute clinical risk trigger detected")
        return LOW, risk_triggers


class RoutingAgent:
    """Routes the message to the appropriate clinic role."""

    def route(self, classification: str, risk_level: str) -> str:
        if risk_level == HIGH:
            return "Provider / urgent clinical review queue"
        if risk_level == MODERATE:
            if classification == "Lab results question":
                return "Nurse triage / provider review queue"
            return "Nurse triage queue"
        if classification == "Medication refill":
            return "Medical assistant refill queue"
        if classification == "Appointment scheduling":
            return "Front desk scheduling queue"
        return "General staff review queue"


class ResponseAgent:
    """Drafts safe responses. Moderate/high risk messages are never auto-sent."""

    def draft(self, classification: str, risk_level: str, assigned_role: str) -> Tuple[str, bool, bool, str]:
        if risk_level == HIGH:
            return (
                "This message has been flagged as high risk and routed for provider review. "
                "No automated response should be sent. If this were a real system, the family would be instructed to seek urgent/emergency care based on clinic policy.",
                True,
                False,
                "Provider review required",
            )

        if risk_level == MODERATE:
            return (
                f"This message has been routed to {assigned_role}. A clinical staff member should review it before any response is sent.",
                True,
                False,
                "Staff review required",
            )

        if classification == "Medication refill":
            response = (
                "Your refill request has been received and routed to the medical assistant refill queue. "
                "The team will review the medication details and follow up if provider approval is needed."
            )
        elif classification == "Appointment scheduling":
            response = (
                "Your appointment request has been received and routed to the front desk scheduling queue. "
                "A team member will help identify available appointment options."
            )
        else:
            response = (
                "Your message has been received and routed for review. A clinic team member will follow up."
            )

        return response, False, True, "Draft response generated"


class EHRIntegrationAgent:
    """Simulates a structured EHR/API payload without connecting to a real EHR."""

    def build_payload(
        self,
        patient_id: str,
        original_message: str,
        classification: str,
        risk_level: str,
        assigned_role: str,
        human_review_required: bool,
        status: str,
    ) -> dict:
        return {
            "patient_id": patient_id,
            "original_message": original_message,
            "message_classification": classification,
            "risk_level": risk_level,
            "assigned_staff_role": assigned_role,
            "review_requirement": "Human review required" if human_review_required else "Low-risk draft only",
            "status": status,
            "integration_note": "Simulated EHR payload only. No real patient data is transmitted.",
        }


def process_message(patient_id: str, message: str) -> TriageResult:
    """Runs the full multi-agent workflow end to end."""

    intake_agent = MessageIntakeAgent()
    classification_agent = ClassificationAgent()
    risk_agent = RiskScoringAgent()
    routing_agent = RoutingAgent()
    response_agent = ResponseAgent()
    ehr_agent = EHRIntegrationAgent()

    cleaned = intake_agent.clean(message)
    classification, classification_triggers = classification_agent.classify(cleaned)
    risk_level, risk_triggers = risk_agent.score(cleaned, classification)
    assigned_role = routing_agent.route(classification, risk_level)
    draft_response, human_review_required, auto_send_allowed, status = response_agent.draft(
        classification, risk_level, assigned_role
    )

    detected_triggers = classification_triggers + risk_triggers
    decision_explanation = (
        f"Detected triggers: {', '.join(detected_triggers)}. "
        f"Message classified as '{classification}', assigned '{risk_level}' risk, "
        f"and routed to '{assigned_role}'."
    )

    ehr_payload = ehr_agent.build_payload(
        patient_id=patient_id,
        original_message=message,
        classification=classification,
        risk_level=risk_level,
        assigned_role=assigned_role,
        human_review_required=human_review_required,
        status=status,
    )

    return TriageResult(
        patient_id=patient_id,
        original_message=message,
        cleaned_message=cleaned,
        classification=classification,
        risk_level=risk_level,
        assigned_role=assigned_role,
        human_review_required=human_review_required,
        auto_send_allowed=auto_send_allowed,
        status=status,
        draft_response=draft_response,
        decision_explanation=decision_explanation,
        detected_triggers=detected_triggers,
        ehr_payload=ehr_payload,
    )
