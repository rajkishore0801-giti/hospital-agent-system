from memory import memory

class MonitoringAgent:
    def run(self):
        hospital = memory.hospital()
        patients = hospital["patients"]
        monitored_summary = {}
        for patient_id, info in patients.items():
            monitored_summary[patient_id] = {
                "location": info["location"],
                "doctor": info["assigned_doctor"],
                "nurse": info["assigned_nurse"],
                "ventilator": info["assigned_ventilator"]
            }
        return monitored_summary