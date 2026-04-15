from memory import memory


class BedAllocatorAgent:
    def run(self, task=None):
        hospital = memory.hospital()
        task = task or {}
        inputs = task.get("inputs", {})
        patient_id = inputs.get("patient_ref") or memory.read("current_patient")

        if not patient_id:
            return {"status": "error", "reason": "No patient selected"}

        patient = hospital["patients"].get(patient_id)
        if not patient:
            return {"status": "error", "reason": "Patient not found"}

        needs_ventilator = inputs.get("needs_ventilator")
        if needs_ventilator is None:
            needs_ventilator = patient.get("care_level") == "ICU"

        bed = self._pick_bed(hospital["beds"], inputs.get("care_level") or patient.get("care_level"), needs_ventilator)
        if not bed:
            return {"status": "blocked", "reason": "No suitable bed available"}

        ventilator = None
        if needs_ventilator:
            ventilator = self._pick_available(hospital["ventilators"])
            if not ventilator:
                return {"status": "blocked", "reason": "No ventilator available"}

        doctor = self._pick_staff(hospital["doctors"], patient_id)
        nurse = self._pick_staff(hospital["nurses"], patient_id)

        if not doctor or not nurse:
            return {"status": "blocked", "reason": "No staff available"}

        hospital["beds"][bed]["occupied"] = True
        patient["location"] = bed

        if ventilator:
            hospital["ventilators"][ventilator]["available"] = False
            patient["assigned_ventilator"] = ventilator

        patient["assigned_doctor"] = doctor
        patient["assigned_nurse"] = nurse

        hospital["doctors"][doctor]["current_patients"].append(patient_id)
        hospital["nurses"][nurse]["current_patients"].append(patient_id)

        return {
            "status": "allocated",
            "patient_id": patient_id,
            "bed": bed,
            "ventilator": ventilator,
            "doctor": doctor,
            "nurse": nurse,
        }

    def _pick_bed(self, beds, care_level, needs_ventilator):
        preferred_prefix = "ICU" if care_level == "ICU" else "WARD"
        ordered_beds = sorted(beds.items(), key=lambda item: (not item[0].startswith(preferred_prefix), item[0]))

        for bed_id, info in ordered_beds:
            if info["occupied"]:
                continue
            if needs_ventilator and not info["ventilator_supported"]:
                continue
            return bed_id

        return None

    def _pick_available(self, resources):
        for resource_id, info in sorted(resources.items()):
            if info["available"]:
                return resource_id
        return None

    def _pick_staff(self, staff_group, patient_id):
        candidates = []
        for staff_id, info in staff_group.items():
            if info["on_duty"]:
                candidates.append((len(info["current_patients"]), staff_id))

        if not candidates:
            return None

        _, selected_staff_id = sorted(candidates)[0]
        if patient_id not in staff_group[selected_staff_id]["current_patients"]:
            return selected_staff_id
        return selected_staff_id
