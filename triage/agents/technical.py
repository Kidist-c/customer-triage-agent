from triage import memory
from triage.agents.base import run_step


def known_issue(state):
    text = state["message"].lower()
    key = "crash" if "crash" in text else "login" if "log" in text or "password" in text else None
    facts = memory.recall("known-issue", key) if key else []
    return ("ok", facts[0]) if facts else ("empty", "")


def diagnostics(state):
    return "ok", "Please send us the app version, your device model and a screenshot of the error."


STRATEGIES = [("known_issue", known_issue), ("diagnostics", diagnostics)]


def technical_agent(state):
    return run_step(state, "technical", STRATEGIES)