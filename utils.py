"""Utility functions for logging, metrics, and formatting."""

from __future__ import annotations

from datetime import datetime
from typing import List, Dict


def make_audit_entry(result) -> Dict[str, object]:
    """Create an audit entry for a completed triage decision."""

    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "message": result.original_message,
        "classification": result.classification,
        "risk_level": result.risk_level,
        "routed_staff_role": result.assigned_role,
        "human_review_required": result.human_review_required,
        "decision_explanation": result.decision_explanation,
    }


def calculate_metrics(audit_log: List[Dict[str, object]]) -> Dict[str, object]:
    """Calculate lightweight operational metrics from the audit log."""

    total = len(audit_log)
    low = sum(1 for item in audit_log if item["risk_level"] == "Low")
    moderate = sum(1 for item in audit_log if item["risk_level"] == "Moderate")
    high = sum(1 for item in audit_log if item["risk_level"] == "High")
    review_required = sum(1 for item in audit_log if item["human_review_required"])

    # Simple business assumption for demonstration purposes only.
    # Assume each automated triage saves about 2.5 minutes of staff sorting time.
    estimated_minutes_saved = round(total * 2.5, 1)
    review_percent = round((review_required / total) * 100, 1) if total else 0

    return {
        "total_messages_processed": total,
        "low_risk_messages": low,
        "moderate_risk_messages": moderate,
        "high_risk_messages": high,
        "estimated_admin_minutes_saved": estimated_minutes_saved,
        "percent_requiring_human_review": review_percent,
    }


def risk_badge(risk_level: str) -> str:
    """Return a readable safety badge for the UI."""

    if risk_level == "High":
        return "🔴 High risk: provider review required"
    if risk_level == "Moderate":
        return "🟡 Moderate risk: staff review required"
    return "🟢 Low risk: draft response allowed"
