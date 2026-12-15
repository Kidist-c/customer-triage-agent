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


def test_failed_step_is_escalated():
    state = run("I was charged twice", faults={"billing.ledger": "error"})
    assert state["action"] == "escalate_to_human"
    assert "human colleague" in state["response"]
