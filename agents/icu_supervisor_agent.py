from memory import memory


class ICUSupervisorAgent:
    def run(self, task=None):
        task = task or {}
        inputs = task.get("inputs", {})
        patient_id = inputs.get("patient_ref") or memory.read("current_patient")
        alerts = memory.read("alerts")

        relevant_alerts = [
            alert for alert in alerts
            if alert.get("patient_id") == patient_id or patient_id is None
        ]

        if not relevant_alerts:
            return {
                "status": "no_escalation_needed",
                "patient_id": patient_id,
            }

        highest_alert = sorted(
            relevant_alerts,
            key=lambda alert: {"critical": 3, "high": 2, "medium": 1, "low": 0}.get(alert["severity"], 0),
            reverse=True,
        )[0]

        decision = "manual_review"
        if highest_alert["severity"] == "critical":
            decision = "immediate_escalation"
        elif highest_alert["severity"] == "high":
            decision = "doctor_review"

        return {
            "status": "escalated",
            "patient_id": patient_id,
            "decision": decision,
            "alert_type": highest_alert["type"],
        }
