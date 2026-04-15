from memory import memory


class DischargeAgent:
    def run(self, task=None):
        hospital = memory.hospital()
        task = task or {}
        inputs = task.get("inputs", {})
        patient_id = inputs.get("patient_ref") or memory.read("current_patient")

        if not patient_id:
            return {"status": "error", "reason": "No active patient selected"}

        patient = hospital["patients"].get(patient_id)
        if not patient:
            return {"status": "error", "reason": "Patient not found"}

        bed = patient["location"]
        doctor = patient["assigned_doctor"]
        nurse = patient["assigned_nurse"]
        ventilator = patient["assigned_ventilator"]

        if bed:
            hospital["beds"][bed]["occupied"] = False
        if ventilator:
            hospital["ventilators"][ventilator]["available"] = True
        if doctor and patient_id in hospital["doctors"][doctor]["current_patients"]:
            hospital["doctors"][doctor]["current_patients"].remove(patient_id)
        if nurse and patient_id in hospital["nurses"][nurse]["current_patients"]:
            hospital["nurses"][nurse]["current_patients"].remove(patient_id)

        patient["status"] = "discharged"
        hospital["discharged_patients"][patient_id] = patient
        del hospital["patients"][patient_id]

        if memory.read("current_patient") == patient_id:
            memory.write("current_patient", None)

        return {
            "status": "discharged",
            "patient_id": patient_id,
        }
