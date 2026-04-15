import json

from llm import ask_llm
from memory import memory
from messaging import build_task
from registry import registry


VALID_PRIORITIES = {"low", "medium", "high", "critical"}


def plan_workflow(goal: str):
    available_agents = list(registry.keys())
    snapshot = memory.planner_snapshot(goal, available_agents)
    llm_plan = _plan_with_llm(snapshot)

    if llm_plan:
        return llm_plan

    return _fallback_plan(snapshot)


def _plan_with_llm(snapshot):
    prompt = f"""
You are a hospital workflow planner for a lightweight multi-agent orchestration PoC.

Return ONLY valid JSON. Do not add markdown fences or commentary.
Do not invent agent names. Use only agents from available_agents.
Build a minimal valid workflow that matches the event and current state.
Execution safety is handled by agents, so focus on planning intent and dependencies.

JSON schema:
{{
  "intent": "string",
  "priority": "low|medium|high|critical",
  "patient_ref": "string or null",
  "requires_followup": true,
  "plan": [
    {{
      "agent": "string",
      "goal": "string",
      "inputs": {{}},
      "depends_on": []
    }}
  ],
  "reasoning": "string",
  "fallback": "manual_review|retry_with_rules"
}}

Planner snapshot:
{json.dumps(snapshot)}
"""

    response = ask_llm(prompt)
    if not response:
        return None

    cleaned = response.replace("```json", "").replace("```", "").strip()

    try:
        plan = json.loads(cleaned)
    except json.JSONDecodeError:
        return None

    if _validate_plan(plan, snapshot["available_agents"]):
        return _normalize_plan(plan)
    return None


def _validate_plan(plan, available_agents):
    if not isinstance(plan, dict):
        return False

    required_keys = {
        "intent",
        "priority",
        "patient_ref",
        "requires_followup",
        "plan",
        "reasoning",
        "fallback",
    }

    if not required_keys.issubset(plan.keys()):
        return False

    if plan["priority"] not in VALID_PRIORITIES:
        return False

    if not isinstance(plan["plan"], list) or not plan["plan"]:
        return False

    seen_agents = []
    for step in plan["plan"]:
        if not isinstance(step, dict):
            return False
        if set(step.keys()) != {"agent", "goal", "inputs", "depends_on"}:
            return False
        if step["agent"] not in available_agents:
            return False
        if not isinstance(step["goal"], str) or not step["goal"].strip():
            return False
        if not isinstance(step["inputs"], dict):
            return False
        if not isinstance(step["depends_on"], list):
            return False
        for dependency in step["depends_on"]:
            if dependency not in seen_agents:
                return False
        seen_agents.append(step["agent"])

    return True


def _normalize_plan(plan):
    normalized_steps = []
    for step in plan["plan"]:
        normalized_steps.append(
            build_task(
                agent=step["agent"],
                goal=step["goal"],
                inputs=step["inputs"],
                depends_on=step["depends_on"],
            )
        )

    return {
        "intent": plan["intent"],
        "priority": plan["priority"],
        "patient_ref": plan["patient_ref"],
        "requires_followup": plan["requires_followup"],
        "plan": normalized_steps,
        "reasoning": plan["reasoning"],
        "fallback": plan["fallback"],
        "source": "llm",
    }


def _fallback_plan(snapshot):
    event_text = snapshot["event"].lower()
    patient_context = snapshot["patient_context"]
    patient_ref = patient_context["patient_id"] if patient_context else None
    needs_ventilator = any(
        phrase in event_text for phrase in ["respiratory distress", "oxygen dropping"]
    )

    if "discharge" in event_text or "ready for discharge" in event_text:
        return {
            "intent": "patient_discharge",
            "priority": "medium",
            "patient_ref": patient_ref,
            "requires_followup": False,
            "plan": [
                build_task(
                    "discharge_agent",
                    "Discharge the patient and release assigned resources",
                    {"patient_ref": patient_ref},
                )
            ],
            "reasoning": "Discharge language detected in the event text.",
            "fallback": "manual_review",
            "source": "rules",
        }

    if "oxygen dropping" in event_text or "anomaly" in event_text:
        return {
            "intent": "patient_deterioration",
            "priority": "high",
            "patient_ref": patient_ref,
            "requires_followup": True,
            "plan": [
                build_task(
                    "monitoring_agent",
                    "Evaluate the patient for telemetry deterioration",
                    {"patient_ref": patient_ref, "event_text": snapshot["event"]},
                ),
                build_task(
                    "icu_supervisor",
                    "Review the alert and decide whether escalation is required",
                    {"patient_ref": patient_ref},
                    depends_on=["monitoring_agent"],
                ),
            ],
            "reasoning": "Telemetry deterioration keywords detected in the event text.",
            "fallback": "manual_review",
            "source": "rules",
        }

    if "hr=0" in event_text or "camera shows movement" in event_text:
        return {
            "intent": "sensor_conflict",
            "priority": "critical",
            "patient_ref": patient_ref,
            "requires_followup": True,
            "plan": [
                build_task(
                    "monitoring_agent",
                    "Validate the sensor conflict and create an alert",
                    {"patient_ref": patient_ref, "event_text": snapshot["event"]},
                ),
                build_task(
                    "icu_supervisor",
                    "Escalate a critical telemetry conflict for immediate review",
                    {"patient_ref": patient_ref},
                    depends_on=["monitoring_agent"],
                ),
            ],
            "reasoning": "Critical sensor conflict detected from event wording.",
            "fallback": "manual_review",
            "source": "rules",
        }

    return {
        "intent": "new_patient_event",
        "priority": "high" if needs_ventilator else "medium",
        "patient_ref": patient_ref,
        "requires_followup": True,
        "plan": [
            build_task(
                "patient_onboarding",
                "Register the incoming patient and create a patient record",
                {"event_text": snapshot["event"], "patient_ref": patient_ref},
            ),
            build_task(
                "bed_allocator",
                "Allocate bed, staff, and equipment appropriate to patient acuity",
                {
                    "patient_ref": patient_ref,
                    "care_level": "ICU" if needs_ventilator else "WARD",
                    "needs_ventilator": needs_ventilator,
                },
                depends_on=["patient_onboarding"],
            ),
            build_task(
                "monitoring_agent",
                "Start or refresh patient monitoring after onboarding",
                {"patient_ref": patient_ref, "event_text": snapshot["event"]},
                depends_on=["patient_onboarding", "bed_allocator"],
            ),
        ],
        "reasoning": "Defaulted to patient intake workflow based on absence of discharge or anomaly language.",
        "fallback": "manual_review",
        "source": "rules",
    }
