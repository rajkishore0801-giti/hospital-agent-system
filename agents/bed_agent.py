from llm import ask_llm
from memory import memory

class BedAllocatorAgent:
    def run(self):
        hospital = memory.read("hospital")
        patient = memory.read("patient")
        beds = hospital["beds"]
        available_beds = [
            bed for bed, info in beds.items()
            if not info["occupied"]
        ]
        prompt = f"""
Patient condition:
{patient}
Available beds:
{available_beds}
Select the best bed.
Return ONLY the bed name.
"""
        decision = ask_llm(prompt).strip()
        # Update hospital state
        hospital["beds"][decision]["occupied"] = True
        memory.write("bed", decision)
        return decision