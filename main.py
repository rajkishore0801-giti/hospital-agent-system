from memory import memory
from messaging import build_message
from planner import plan_workflow
from registry import registry


def print_state():
    hospital = memory.hospital()
    print("\nCurrent Hospital State:\n")
    for category, data in hospital.items():
        print(f"{category}: {data}")


def print_plan(plan_contract):
    print("\nPlanner Output:\n")
    print(
        {
            "intent": plan_contract["intent"],
            "priority": plan_contract["priority"],
            "patient_ref": plan_contract["patient_ref"],
            "reasoning": plan_contract["reasoning"],
            "source": plan_contract["source"],
        }
    )
    print("Plan steps:")
    for task in plan_contract["plan"]:
        print(f"- {task['agent']} depends_on={task['depends_on']} goal={task['goal']}")


def execute_plan(plan_contract):
    print("\nExecution Trace:\n")
    task_status = {}
    memory.clear_tasks()
    for task in plan_contract["plan"]:
        memory.add_task(task)

    for task in memory.read("tasks"):
        unresolved_dependencies = [
            dependency for dependency in task["depends_on"]
            if task_status.get(dependency) != "completed"
        ]
        if unresolved_dependencies:
            task["status"] = "blocked"
            result = {
                "status": "blocked",
                "reason": f"Unresolved dependencies: {unresolved_dependencies}",
            }
        else:
            result = _run_task(task)

        task["status"] = result.get("status", "completed")
        if task["status"] in {"allocated", "patient_created", "existing_patient_selected", "monitoring_ok", "alert_created", "escalated", "discharged"}:
            task_status[task["agent"]] = "completed"
        elif task["status"] == "completed":
            task_status[task["agent"]] = "completed"
        else:
            task_status[task["agent"]] = task["status"]

        memory.add_trace(
            {
                "agent": task["agent"],
                "status": task["status"],
                "result": result,
            }
        )

        print(f"{task['agent']} -> {result}")
        _emit_followup_messages(task, result, plan_contract["plan"])


def print_state_changes():
    changes = memory.diff()
    if changes:
        print("\nSTATE CHANGES:\n")
        for change in changes:
            print(change)
    else:
        print("\nNo state changes detected.")


def print_messages():
    messages = memory.read("messages")
    if not messages:
        print("\nNo A2A messages emitted.")
        return

    print("\nA2A Messages:\n")
    for message in messages:
        print(message)


def _run_task(task):
    agent = registry.get(task["agent"])
    if not agent:
        return {"status": "error", "reason": "Unknown agent"}

    task_inputs = task["inputs"]
    if task_inputs.get("patient_ref") is None and memory.read("current_patient"):
        task_inputs["patient_ref"] = memory.read("current_patient")

    return agent.run(task)


def _emit_followup_messages(task, result, full_plan):
    for downstream_task in full_plan:
        if task["agent"] not in downstream_task["depends_on"]:
            continue
        memory.add_message(
            build_message(
                from_agent=task["agent"],
                to_agent=downstream_task["agent"],
                message_type="task_result",
                payload={
                    "upstream_status": result.get("status"),
                    "patient_ref": result.get("patient_id") or memory.read("current_patient"),
                },
            )
        )


def main():
    print("\nHospital Command Center Agent Runtime\n")
    print_state()
    while True:
        event = input("\nEnter event (or type exit): ")
        if event.lower() == "exit":
            break

        memory.write("messages", [])
        memory.write("execution_trace", [])
        memory.set_event(event)
        snapshot = memory.planner_snapshot(event, list(registry.keys()))
        if snapshot["patient_context"]:
            memory.write("current_patient", snapshot["patient_context"]["patient_id"])
        memory.snapshot()

        plan_contract = plan_workflow(event)
        print_plan(plan_contract)
        execute_plan(plan_contract)
        print_messages()
        print_state_changes()


if __name__ == "__main__":
    main()
