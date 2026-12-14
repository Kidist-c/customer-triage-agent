from triage.classifier import classify
from triage.state import TriageState


def intake(state: TriageState) -> dict:
    message = state.get("message", "").strip()
    return {"message": message, "history": ["intake"]}


def triage_agent(state: TriageState) -> dict:
    result = classify(state["message"])
    note = f"triage:{'+'.join(result['categories'])}:{result['urgency']}"
    return {**result, "history": [note]}


def synthesize(state: TriageState) -> dict:
    texts = [f["text"] for f in state["findings"]]
    return {"action": "auto_reply", "response": " ".join(texts)}