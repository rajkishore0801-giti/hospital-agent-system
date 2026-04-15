# Philips Healthcare Multi-Agent Workflow Orchestration PoC

This repository is a lightweight proof-of-concept for a hospital workflow orchestration system built for a Philips placement evaluation task.

The system demonstrates:

- an LLM-assisted planner using `phi3`
- modular deterministic worker agents
- shared MCP-style memory/resources
- A2A-style task and message handoffs
- dynamic workflow composition instead of fixed single-step routing

## Architecture

- `main.py`
  Runtime loop. Accepts events, requests a plan, executes tasks, and prints A2A messages plus state diffs.
- `planner.py`
  Produces a validated JSON workflow contract. Uses `phi3` first and falls back to deterministic rules when needed.
- `registry.py`
  Registers available agents.
- `memory.py`
  Shared in-memory hospital state, planner snapshot builder, task list, alert list, event log, and execution trace.
- `messaging.py`
  Minimal A2A-style task and message envelope helpers.
- `agents/`
  Deterministic domain agents:
  - `patient_onboarding`
  - `bed_allocator`
  - `monitoring_agent`
  - `icu_supervisor`
  - `discharge_agent`

## Design Choice

The planner is the only LLM-assisted component.

- `phi3` handles semantic interpretation and dynamic workflow planning
- worker agents execute deterministic state transitions
- hospital safety logic stays in code, not in free-form model output

This keeps the PoC explainable, frugal, and demo-friendly.

## Planner Contract

The planner returns one JSON object with:

```json
{
  "intent": "string",
  "priority": "low|medium|high|critical",
  "patient_ref": "string or null",
  "requires_followup": true,
  "plan": [
    {
      "agent": "string",
      "goal": "string",
      "inputs": {},
      "depends_on": []
    }
  ],
  "reasoning": "string",
  "fallback": "manual_review|retry_with_rules"
}
```

## Example Scenarios

Input:

```text
Respiratory distress patient arrives
```

Typical plan:

```text
patient_onboarding -> bed_allocator -> monitoring_agent
```

Input:

```text
patient_1 oxygen dropping
```

Typical plan:

```text
monitoring_agent -> icu_supervisor
```

Input:

```text
patient_1 ready for discharge
```

Typical plan:

```text
discharge_agent
```

## Run

1. Ensure Ollama is installed and `phi3` is available locally.
2. Install Python dependencies.
3. Start the CLI runtime.

```powershell
.\venv\Scripts\python.exe main.py
```

## Notes

- This is a PoC, not a production backend.
- The implementation is intentionally lightweight and single-process.
- A2A and MCP are represented as protocol-shaped coordination patterns inside a local demo runtime.
