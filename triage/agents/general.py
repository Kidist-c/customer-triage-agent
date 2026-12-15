from triage import memory
from triage.agents.base import run_step


def faq(state):
    if state["category"] == "unclear":
        return "ok", "Could you tell us more? Is this about billing, the app, delivery or something else?"
    facts = memory.recall("faq", "general")
    return ("ok", facts[0]) if facts else ("empty", "")


STRATEGIES = [("faq", faq)]


def general_agent(state):
    return run_step(state, "general", STRATEGIES)