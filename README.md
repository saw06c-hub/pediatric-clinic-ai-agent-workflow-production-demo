# Pediatric Clinic AI Agent Workflow: Production Demo

This is a lightweight proof-of-concept Streamlit application that demonstrates how a pediatric outpatient clinic could use a coordinated AI agent workflow to triage patient portal messages.

## Project Overview

The system simulates multiple agents working together:

1. **Message Intake Agent**: Cleans and standardizes incoming patient messages.
2. **Classification Agent**: Classifies messages as medication refill, appointment scheduling, lab question, urgent concern, or general review.
3. **Risk Scoring Agent**: Assigns low, moderate, or high risk based on symptom patterns.
4. **Routing Agent**: Routes messages to the appropriate clinic role.
5. **Response Agent**: Drafts low-risk responses and escalates higher-risk messages.
6. **EHR Integration Agent**: Creates a simulated EHR/API payload.
7. **Audit / Metrics Utilities**: Tracks triage decisions and operational metrics.

## Important Safety Note

This project is a classroom proof of concept only. It is **not** a diagnostic tool, clinical decision-making tool, or substitute for medical judgment. Moderate and high-risk messages are intentionally routed for human review.

## How to Run Locally

From inside this project folder, run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Then open the local Streamlit URL, usually:

```text
http://localhost:8501
```

## Sample Messages to Test

Try these in the app:

- `I need a refill for my child's ADHD medication.`
- `Can I schedule a sick visit for tomorrow?`
- `Can someone explain my child's lab results?`
- `My child has trouble breathing and is wheezing.`
- `My 2 month old infant has a fever.`
- `My child has fever and vomiting all night.`
- `My child developed a rash after medication.`
- `My child had a seizure this morning.`
- `My child has diarrhea and no wet diapers today.`

## Files

- `streamlit_app.py`: Streamlit interface and dashboard
- `clinic_agents.py`: Core multi-agent workflow logic
- `utils.py`: Audit log, metrics, and UI helper functions
- `requirements.txt`: Python dependencies
- `README.md`: Project documentation

## Future Production Enhancements

A real implementation would require:

- EHR/EMR integration through approved APIs
- HIPAA-compliant hosting and storage
- Role-based access control
- Authentication and audit governance
- Clinical validation and safety testing
- Human-in-the-loop review workflows
