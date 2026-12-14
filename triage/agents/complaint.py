from triage.agents.base import run_step


def escalate(state):
    # Phase 6: also open a ticket in SQLite
    return "ok", "We are sorry. Your complaint has been escalated to a senior agent."


STRATEGIES = [("escalate", escalate)]


def complaint_agent(state):
    return run_step(state, "complaint", STRATEGIES)