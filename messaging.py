def build_task(agent, goal, inputs=None, depends_on=None):
    return {
        "agent": agent,
        "goal": goal,
        "inputs": inputs or {},
        "depends_on": depends_on or [],
        "status": "pending",
    }


def build_message(from_agent, to_agent, message_type, payload):
    return {
        "from_agent": from_agent,
        "to_agent": to_agent,
        "message_type": message_type,
        "payload": payload,
    }
