from triage.agents.base import run_step


def delivery_policy(state):
    # Phase 5: read the policy from PeTTa
    return "ok", "Standard delivery takes 3 to 5 working days."


STRATEGIES = [("policy", delivery_policy)]


def shipping_agent(state):
    return run_step(state, "shipping", STRATEGIES)