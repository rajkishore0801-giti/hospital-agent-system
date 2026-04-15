from hospital_database_json import hospital_state
import copy

class MCPMemory:
    def __init__(self):
        self.context = {
            "patient": {},
            "current_patient": None,
            "bed": None,
            "equipment": [],
            "alerts": [],
            "appointments": [],
            "education_notes": [],
            "compliance_status": None,
            "hospital": hospital_state
        }
        self.previous_state = copy.deepcopy(hospital_state)

    def read(self, key):
        return self.context.get(key)
    def write(self, key, value):
        self.context[key] = value
    def hospital(self):
        return self.context["hospital"]
    def snapshot(self):
        self.previous_state = copy.deepcopy(self.context["hospital"])
    def diff(self):
        changes = []
        current = self.context["hospital"]
        previous = self.previous_state

        for category in current:
            for item in current[category]:
                if item not in previous.get(category, {}):
                    changes.append(
                        f"{category}.{item} created → "
                        f"{current[category][item]}"
                    )
                    continue
                if current[category][item] != previous[category][item]:
                    changes.append(
                        f"{category}.{item} changed from "
                        f"{previous[category][item]} → "
                        f"{current[category][item]}"
                    )
        return changes
memory = MCPMemory()