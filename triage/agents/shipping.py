from triage import memory
from triage.agents.base import run_step


def delivery_policy(state):
    facts = memory.recall("policy", "shipping")
    return ("ok", facts[0]) if facts else ("empty", "")


STRATEGIES = [("policy", delivery_policy)]


def shipping_agent(state):
    return run_step(state, "shipping", STRATEGIES)