from memory import memory


class MonitoringAgent:
    def run(self, task=None):
        hospital = memory.hospital()
        task = task or {}
        inputs = task.get("inputs", {})
        event_text = (inputs.get("event_text") or memory.read("event") or "").lower()
        patient_id = inputs.get("patient_ref") or memory.read("current_patient")

        if patient_id and patient_id in hospital["patients"]:
            patient = hospital["patients"][patient_id]
            patient["condition"] = inputs.get("condition") or memory.read("event")
        else:
            patient = None

        alert = self._detect_alert(event_text, patient_id)
        if alert:
            memory.add_alert(alert)
            return {
                "status": "alert_created",
                "alert": alert,
            }

        monitored_summary = {}
        for current_patient_id, info in hospital["patients"].items():
            monitored_summary[current_patient_id] = {
                "location": info["location"],
                "doctor": info["assigned_doctor"],
                "nurse": info["assigned_nurse"],
                "ventilator": info["assigned_ventilator"],
                "severity": info.get("severity"),
            }

        return {
            "status": "monitoring_ok",
            "patients": monitored_summary,
            "patient_checked": patient["condition"] if patient else None,
        }

    def _detect_alert(self, event_text, patient_id):
        if "oxygen dropping" in event_text:
            return {
                "patient_id": patient_id,
                "type": "oxygen_drop",
                "severity": "high",
                "status": "active",
            }
        if "hr=0" in event_text or "heart rate 0" in event_text:
            return {
                "patient_id": patient_id,
                "type": "sensor_conflict",
                "severity": "critical",
                "status": "active",
            }
        return None
