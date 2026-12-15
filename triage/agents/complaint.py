from triage import db
from triage.agents.base import run_step


def escalate(state):
    db.open_ticket(state.get("inquiry_id", "none"), "complaint", "high")
    return "ok", "We are sorry. Your complaint has been escalated to a senior agent."


STRATEGIES = [("escalate", escalate)]


def complaint_agent(state):
    return run_step(state, "complaint", STRATEGIES)