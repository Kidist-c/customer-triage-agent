from triage.agents.base import run_step


def known_issue(state):
    # Phase 5: look up the fix in PeTTa
    return "ok", "Update the app to the latest version, then restart your phone."


def diagnostics(state):
    return "ok", "Please send us the app version, your device model and a screenshot of the error."


STRATEGIES = [("known_issue", known_issue), ("diagnostics", diagnostics)]


def technical_agent(state):
    return run_step(state, "technical", STRATEGIES)