from triage.state import TriageState


def intake(state: TriageState) -> dict:
    message = state.get("message", "").strip()
    return {"message": message, "history": ["intake"]}


def triage_agent(state: TriageState) -> dict:
    # Temporary: real classification comes in Phase 3
    return {"category": "billing", "history": ["triage:billing"]}


def synthesize(state: TriageState) -> dict:
    texts = [f["text"] for f in state["findings"]]
    return {"action": "auto_reply", "response": " ".join(texts)}