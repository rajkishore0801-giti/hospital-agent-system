from memory import memory

class DischargeAgent:
    def run(self):
        hospital = memory.hospital()
        patient_id = memory.read("current_patient")
        if not patient_id:
            return "No active patient selected"
        patient = hospital["patients"].get(patient_id)
        if not patient:
            return "Patient not found"
        bed = patient["location"]
        doctor = patient["assigned_doctor"]
        nurse = patient["assigned_nurse"]
        ventilator = patient["assigned_ventilator"]
        if bed:
            hospital["beds"][bed]["occupied"] = False
        if ventilator:
            hospital["ventilators"][ventilator]["available"] = True
        if doctor:
            hospital["doctors"][doctor]["current_patients"].remove(patient_id)
        if nurse:
            hospital["nurses"][nurse]["current_patients"].remove(patient_id)
        hospital["discharged_patients"][patient_id] = patient
        del hospital["patients"][patient_id]
        memory.write("current_patient", None)
        return f"{patient_id} discharged successfully"