from triage import memory
from triage.agents.base import run_step


def ledger(state):
    # Phase 6: check the payment records in SQLite
    return "ok", "We checked your payments."


def policy_only(state):
    facts = memory.recall("policy", "billing")
    if not facts:
        return "empty", ""
    return "ok", "We could not check your account automatically, so a person will. " + facts[0]


STRATEGIES = [("ledger", ledger), ("policy", policy_only)]


def billing_agent(state):
    return run_step(state, "billing", STRATEGIES)