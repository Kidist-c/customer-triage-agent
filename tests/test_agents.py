import pytest

from triage.agents import MODULES


def run(agent, strategy=0, **extra):
    state = {"plan": [{"agent": agent, "strategy": strategy}], "category": agent,
             "message": "the app crashes", "customer_id": "C001", **extra}
    node = getattr(MODULES[agent], f"{agent}_agent")
    return node(state)["findings"][0]


@pytest.mark.parametrize("agent", list(MODULES))
def test_every_agent_succeeds(agent):
    finding = run(agent)
    assert finding["status"] == "ok" and finding["text"]


@pytest.mark.parametrize("fault", ["error", "empty"])
def test_broken_tool_is_reported_not_raised(fault):
    finding = run("billing", faults={"billing.ledger": fault})
    assert finding["status"] == fault


def test_second_strategy_can_be_chosen():
    assert run("billing", strategy=1)["strategy"] == "policy"
