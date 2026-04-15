from memory import memory


class PatientOnboardingAgent:
    def run(self, task=None):
        hospital = memory.hospital()
        task = task or {}
        inputs = task.get("inputs", {})
        event_text = inputs.get("event_text") or memory.read("event") or ""
        patient_ref = inputs.get("patient_ref")

        if patient_ref and patient_ref in hospital["patients"]:
            memory.write("current_patient", patient_ref)
            return {
                "status": "existing_patient_selected",
                "patient_id": patient_ref,
            }

        new_patient_id = f"patient_{len(hospital['patients']) + 1}"
        severity = self._infer_severity(event_text)
        care_level = "ICU" if severity in {"high", "critical"} else "WARD"

        hospital["patients"][new_patient_id] = {
            "condition": event_text,
            "location": None,
            "assigned_doctor": None,
            "assigned_nurse": None,
            "assigned_ventilator": None,
            "status": "admitted",
            "severity": severity,
            "care_level": care_level,
        }

        memory.write("current_patient", new_patient_id)

        return {
            "status": "patient_created",
            "patient_id": new_patient_id,
            "severity": severity,
            "care_level": care_level,
        }

    def _infer_severity(self, event_text):
        lowered = event_text.lower()
        if any(word in lowered for word in ["hr=0", "critical", "crash", "cardiac arrest"]):
            return "critical"
        if any(word in lowered for word in ["respiratory distress", "oxygen dropping", "anomaly"]):
            return "high"
        if any(word in lowered for word in ["pain", "fever", "arrives"]):
            return "medium"
        return "low"
