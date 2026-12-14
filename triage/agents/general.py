from triage.agents.base import run_step


def faq(state):
    if state["category"] == "unclear":
        return "ok", "Could you tell us more? Is this about billing, the app, delivery or something else?"
    # Phase 5: read the FAQ from PeTTa
    return "ok", "We are open Monday to Friday, 08:30 to 17:30."


STRATEGIES = [("faq", faq)]


def general_agent(state):
    return run_step(state, "general", STRATEGIES)