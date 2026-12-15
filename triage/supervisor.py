"""Supervisor: builds the plan, chooses the next node, writes the reply."""
from triage import memory
from triage.classifier import classify
from triage.state import TriageState


def intake(state: TriageState) -> dict:
    message = state.get("message", "").strip()
    return {"message": message, "history": ["intake"]}


def triage_agent(state: TriageState) -> dict:
    result = classify(state["message"])
    note = f"triage:{'+'.join(result['categories'])}:{result['urgency']}"
    return {**result, "history": [note]}


def build_plan(state: TriageState) -> list[dict]:
    agents = ["general" if c == "unclear" else c for c in state["categories"]]
    if state["urgency"] == "high" and "complaint" not in agents:
        agents.insert(0, "complaint")         # urgent means a person must see it
    return [{"agent": a, "strategy": 0} for a in dict.fromkeys(agents)]


def supervisor(state: TriageState) -> dict:
    if "plan" not in state:                   # first visit, right after triage
        plan = build_plan(state)
        return {"plan": plan, "replans": 0, "next_step": plan[0]["agent"]}
    last = state["findings"][-1]
    if last["status"] != "ok":
        return {"next_step": "replan"}
    plan = state["plan"][1:]                  # this step is finished
    return {"plan": plan, "next_step": plan[0]["agent"] if plan else "synthesize"}


def synthesize(state: TriageState) -> dict:
    done = [f for f in state["findings"] if f["status"] == "ok"]
    failed = [h for h in state["history"] if h.startswith("replanner:escalate")]
    if failed or any(f["agent"] == "complaint" for f in done):
        action = "escalate_to_human"
    elif state["category"] == "unclear":
        action = "ask_clarification"
    else:
        action = "auto_reply"
    parts = [f["text"] for f in done]
    past = memory.history(state.get("customer_id", ""))
    if any(n.startswith(state["category"] + ":") for n in past):
        parts.insert(0, "We can see you have contacted us about this before.")
    if failed:
        parts.append("Part of your request needs a human colleague, who will contact you.")
    return {"action": action, "response": " ".join(parts)}

def save_memory(state: TriageState) -> dict:
    if state.get("customer_id"):
        memory.remember_history(state["customer_id"],
                                f"{state['category']}: {state['message']}")
    return {}