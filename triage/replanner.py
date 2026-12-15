"""Change the plan when a strategy fails. Bounded, so the graph always ends."""
from triage import db
from triage.agents import MODULES
from triage.state import TriageState

MAX_REPLANS = 3


def replanner(state: TriageState) -> dict:
    step, rest = state["plan"][0], state["plan"][1:]
    agent, tried = step["agent"], step["strategy"]
    failure = state["findings"][-1]["status"]                  # "empty" or "error"
    strategies = MODULES[agent].STRATEGIES
    replans = state["replans"] + 1
    # An error may be temporary: retry the same strategy once.
    if failure == "error" and not step.get("retried") and replans <= MAX_REPLANS:
        new, note = [{**step, "retried": True}] + rest, f"retry:{agent}"
    elif tried + 1 < len(strategies) and replans <= MAX_REPLANS:
        new, note = [{"agent": agent, "strategy": tried + 1}] + rest, f"switch:{agent}"
    else:
        db.open_ticket(state.get("inquiry_id", "none"), f"unresolved_{agent}", "high")
        new, note = rest, f"escalate:{agent}"
    return {"plan": new, "replans": replans,
            "next_step": new[0]["agent"] if new else "synthesize",
            "history": [f"replanner:{note}"]}