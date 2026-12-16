from triage import memory
from triage.agents.base import run_step


def known_issue(state):
    fix = memory.known_fix(state["message"])
    return ("ok", fix) if fix else ("empty", "")
def diagnostics(state):
    return "ok", "Please send us the app version, your device model and a screenshot of the error."


STRATEGIES = [("known_issue", known_issue), ("diagnostics", diagnostics)]


def technical_agent(state):
    return run_step(state, "technical", STRATEGIES)