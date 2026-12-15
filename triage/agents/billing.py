from triage import db, memory
from triage.agents.base import run_step

def ledger(state):
    rows = db.payments(state.get("customer_id", ""))
    if not rows:
        return "empty", ""
    if len(rows) != len(set(rows)):
        db.open_ticket(state.get("inquiry_id", "none"), "duplicate_charge", "normal")
        return "ok", "We found a duplicate charge. " + " ".join(memory.recall("policy", "billing"))
    return "ok", "We checked your account and found no duplicate charge."


def policy_only(state):
    facts = memory.recall("policy", "billing")
    if not facts:
        return "empty", ""
    db.open_ticket(state.get("inquiry_id", "none"), "billing_manual_check", "normal")
    return "ok", "We could not check your account automatically, so a person will. " + facts[0]

STRATEGIES = [("ledger", ledger), ("policy", policy_only)]


def billing_agent(state):
    return run_step(state, "billing", STRATEGIES)