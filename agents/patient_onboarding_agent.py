from memory import memory
from llm import ask_llm
import json
import ast


class PatientOnboardingAgent:

    def run(self):

        hospital = memory.hospital()
        patient_event = memory.read("patient")

        patients = hospital["patients"]

        # create new patient ID dynamically
        new_patient_id = f"patient_{len(patients) + 1}"

        patients[new_patient_id] = {
            "condition": patient_event,
            "location": None,
            "assigned_doctor": None,
            "assigned_nurse": None,
            "assigned_ventilator": None
        }

        beds = hospital["beds"]
        ventilators = hospital["ventilators"]
        doctors = hospital["doctors"]
        nurses = hospital["nurses"]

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

        available_nurses = [
            n for n, info in nurses.items()
            if info["on_duty"]
        ]

        # safety check before LLM call
        if not available_beds or not available_ventilators or not available_doctors or not available_nurses:
            return "Insufficient hospital resources for onboarding"

        prompt = f"""
Select the best available hospital resources for this patient.

Patient condition:
{patient_event}

Available beds:
{available_beds}

Available ventilators:
{available_ventilators}

Available doctors:
{available_doctors}

Available nurses:
{available_nurses}

Return ONLY a valid Python dictionary in this format:

{{"bed": "...", "ventilator": "...", "doctor": "...", "nurse": "..."}}

Example:

{{"bed": "ICU_1", "ventilator": "vent_1", "doctor": "doc_1", "nurse": "nurse_1"}}

Return ONLY the dictionary. No explanation.
"""

        allocation = ask_llm(prompt)

        allocation = allocation.replace("```json", "").replace("```", "").strip()

        # attempt structured parsing
        try:
            allocation = json.loads(allocation)
        except:
            try:
                allocation = ast.literal_eval(allocation)
            except:
                # fallback deterministic allocation
                allocation = {
                    "bed": available_beds[0],
                    "ventilator": available_ventilators[0],
                    "doctor": available_doctors[0],
                    "nurse": available_nurses[0],
                }

        bed = allocation["bed"]
        ventilator = allocation["ventilator"]
        doctor = allocation["doctor"]
        nurse = allocation["nurse"]

        # update hospital state

        hospital["beds"][bed]["occupied"] = True
        hospital["ventilators"][ventilator]["available"] = False

        patients[new_patient_id]["location"] = bed
        patients[new_patient_id]["assigned_doctor"] = doctor
        patients[new_patient_id]["assigned_nurse"] = nurse
        patients[new_patient_id]["assigned_ventilator"] = ventilator

        hospital["doctors"][doctor]["current_patients"].append(new_patient_id)
        hospital["nurses"][nurse]["current_patients"].append(new_patient_id)

        memory.write("current_patient", new_patient_id)

        return {
            "patient_id": new_patient_id,
            "allocation": allocation
        }