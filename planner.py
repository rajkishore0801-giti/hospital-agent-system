import ast
from llm import ask_llm
from registry import registry
from memory import memory

def plan_workflow(goal: str):
    hospital = memory.hospital()
    available_agents = list(registry.keys())
    beds = hospital["beds"]
    ventilators = hospital["ventilators"]
    doctors = hospital["doctors"]
    patients = hospital["patients"]
    available_beds = [
        bed for bed, info in beds.items()
        if not info["occupied"]
    ]
    available_ventilators = [
        v for v, info in ventilators.items()
        if info["available"]
    ]
    available_doctors = [
        d for d, info in doctors.items()
        if info["on_duty"]
    ]
    existing_patients = list(patients.keys())
    icu_full = len(available_beds) == 0
    ventilators_unavailable = len(available_ventilators) == 0
    doctors_unavailable = len(available_doctors) == 0
    prompt = f"""
You are an intelligent hospital workflow planner agent.

Select the correct workflow agents based on:

- whether a new patient arrives
- whether an existing patient condition changes
- whether telemetry anomaly occurs
- whether patient discharge is requested
- hospital resource availability

HOSPITAL STATE:

Available beds:
{available_beds}

Available ventilators:
{available_ventilators}

Available doctors:
{available_doctors}

Existing patients:
{existing_patients}

ICU full:
{icu_full}

Ventilators unavailable:
{ventilators_unavailable}

Doctors unavailable:
{doctors_unavailable}

AVAILABLE AGENTS:
{available_agents}

EVENT:
{goal}

Return ONLY a Python list.
Examples:
["patient_onboarding"]
["monitoring_agent"]
["icu_supervisor"]
["discharge_agent"]
"""
    response = ask_llm(prompt)
    response = response.replace("```python", "").replace("```", "").strip()
    try:
        parsed = ast.literal_eval(response)
        if isinstance(parsed, list):
            return parsed
        return []

    except Exception:
        return []