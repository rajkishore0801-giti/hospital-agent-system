from hospital_database_json import hospital_state
import copy


class MCPMemory:
    def __init__(self):
        self._initial_hospital_state = copy.deepcopy(hospital_state)
        self.context = {
            "event": None,
            "event_log": [],
            "current_patient": None,
            "alerts": [],
            "tasks": [],
            "messages": [],
            "execution_trace": [],
            "hospital": copy.deepcopy(hospital_state),
        }
        self.previous_state = copy.deepcopy(self.context["hospital"])

    def reset(self):
        self.context["event"] = None
        self.context["event_log"] = []
        self.context["current_patient"] = None
        self.context["alerts"] = []
        self.context["tasks"] = []
        self.context["messages"] = []
        self.context["execution_trace"] = []
        self.context["hospital"] = copy.deepcopy(self._initial_hospital_state)
        self.previous_state = copy.deepcopy(self.context["hospital"])

    def read(self, key):
        return self.context.get(key)

    def write(self, key, value):
        self.context[key] = value

    def hospital(self):
        return self.context["hospital"]

    def set_event(self, event_text):
        self.context["event"] = event_text
        self.context["event_log"].append(event_text)

    def add_alert(self, alert):
        self.context["alerts"].append(alert)

    def add_task(self, task):
        self.context["tasks"].append(task)

    def clear_tasks(self):
        self.context["tasks"] = []

    def add_message(self, message):
        self.context["messages"].append(message)

    def add_trace(self, entry):
        self.context["execution_trace"].append(entry)

    def snapshot(self):
        self.previous_state = copy.deepcopy(self.context["hospital"])

    def planner_snapshot(self, event_text, available_agents):
        hospital = self.hospital()
        patient_ref = self._detect_patient_reference(event_text)
        patient_context = None

        if patient_ref:
            patient = hospital["patients"].get(patient_ref)
            if patient:
                patient_context = {
                    "patient_id": patient_ref,
                    "condition": patient["condition"],
                    "location": patient["location"],
                    "assigned_doctor": patient["assigned_doctor"],
                    "assigned_nurse": patient["assigned_nurse"],
                    "assigned_ventilator": patient["assigned_ventilator"],
                }

        return {
            "event": event_text,
            "hospital_summary": {
                "active_patients": len(hospital["patients"]),
                "discharged_patients": len(hospital["discharged_patients"]),
                "icu_beds_available": self._available_bed_count("ICU"),
                "ward_beds_available": self._available_bed_count("WARD"),
                "ventilators_available": self._available_ventilator_count(),
                "doctors_on_duty": self._on_duty_count("doctors"),
                "nurses_on_duty": self._on_duty_count("nurses"),
                "active_alerts": len(self.context["alerts"]),
            },
            "patient_context": patient_context,
            "available_agents": available_agents,
            "recent_alerts": self.context["alerts"][-3:],
        }

    def diff(self):
        changes = []
        current = self.context["hospital"]
        previous = self.previous_state

        for category in current:
            previous_items = previous.get(category, {})
            current_items = current.get(category, {})

            for item in current_items:
                if item not in previous_items:
                    changes.append(
                        f"{category}.{item} created -> {current_items[item]}"
                    )
                    continue
                if current_items[item] != previous_items[item]:
                    changes.append(
                        f"{category}.{item} changed from "
                        f"{previous_items[item]} -> {current_items[item]}"
                    )

            for item in previous_items:
                if item not in current_items:
                    changes.append(
                        f"{category}.{item} deleted -> {previous_items[item]}"
                    )

        return changes

    def _detect_patient_reference(self, event_text):
        if not event_text:
            return None
        for patient_id in self.hospital()["patients"]:
            if patient_id in event_text:
                return patient_id
        return None

    def _available_bed_count(self, prefix):
        beds = self.hospital()["beds"]
        return sum(
            1 for bed_id, info in beds.items()
            if bed_id.startswith(prefix) and not info["occupied"]
        )

    def _available_ventilator_count(self):
        ventilators = self.hospital()["ventilators"]
        return sum(1 for info in ventilators.values() if info["available"])

    def _on_duty_count(self, role):
        staff = self.hospital()[role]
        return sum(1 for info in staff.values() if info["on_duty"])


memory = MCPMemory()
