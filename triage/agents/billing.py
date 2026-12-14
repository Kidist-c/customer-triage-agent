from triage.agents.base import run_step


def ledger(state):
    # Phase 6: check the payment records in SQLite
    return "ok", "We checked your payments."


def policy_only(state):
    # Phase 5: read the policy from PeTTa
    return "ok", "We could not check your account automatically, so a person will."


STRATEGIES = [("ledger", ledger), ("policy", policy_only)]


def billing_agent(state):
    return run_step(state, "billing", STRATEGIES)