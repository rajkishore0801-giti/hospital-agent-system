from planner import plan_workflow
from registry import registry
from memory import memory

def print_state():
    hospital = memory.hospital()
    print("\nCurrent Hospital State:\n")
    for category, data in hospital.items():
        print(f"{category}: {data}")

def execute_plan(plan):
    print("\nExecution Trace:\n")
    for agent_name in plan:
        agent = registry.get(agent_name)
        if agent:
            result = agent.run()
            print(f"{agent_name} → {result}")

def print_state_changes():
    changes = memory.diff()
    if changes:
        print("\nSTATE CHANGES:\n")
        for change in changes:
            print(change)
    else:
        print("\nNo state changes detected.")

def detect_patient_reference(event):
    hospital = memory.hospital()
    for patient_id in hospital["patients"]:
        if patient_id in event:
            memory.write("current_patient", patient_id)
            return

def main():
    print("\nHospital Command Center Agent Runtime\n")
    print_state()
    while True:
        event = input("\nEnter event (or type exit): ")
        if event.lower() == "exit":
            break
        memory.write("patient", event)
        detect_patient_reference(event)
        memory.snapshot()
        plan = plan_workflow(event)
        if not plan:
            print("No suitable workflow agent selected.")
            continue

        print("\nGenerated Plan:\n", plan)
        execute_plan(plan)
        print_state_changes()

if __name__ == "__main__":
    main()