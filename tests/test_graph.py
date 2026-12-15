import pytest

from triage.graph import build_graph


def run(message, **extra):
    return build_graph().invoke({"customer_id": "C001", "message": message, **extra})


def agents_used(state):
    return [f["agent"] for f in state["findings"]]


@pytest.mark.parametrize("message, agents, action", [
    ("I was charged twice this month", ["billing"], "auto_reply"),
    ("I can't log in to pay my invoice", ["technical", "billing"], "auto_reply"),
    ("URGENT: the app crashes", ["complaint", "technical"], "escalate_to_human"),
    ("This is unacceptable", ["complaint"], "escalate_to_human"),
    ("Help, it is not working", ["general"], "ask_clarification"),
])
def test_supervisor_coordinates_agents(message, agents, action):
    state = run(message)
    assert agents_used(state) == agents
    assert state["action"] == action

def test_retry_then_switch_strategy():
    s = run("I was charged twice", faults={"billing.ledger": "error"})
    assert [h for h in s["history"] if h.startswith(("billing", "replanner"))] == [
        "billing:ledger:error", "replanner:retry:billing",
        "billing:ledger:error", "replanner:switch:billing", "billing:policy:ok"]
    assert s["action"] == "auto_reply" and "a person will" in s["response"]


def test_empty_result_switches_without_retry():
    s = run("The app crashes", faults={"technical.known_issue": "empty"})
    assert "replanner:switch:technical" in s["history"]
    assert "screenshot" in s["response"]


def test_everything_failing_still_ends():
    s = run("charged twice and the app crashes", faults={
        "billing.ledger": "error", "billing.policy": "error",
        "technical.known_issue": "error", "technical.diagnostics": "error"})
    assert s["action"] == "escalate_to_human"

