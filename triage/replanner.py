"""Temporary version: give up on a failed step. Phase 8 adds retry and switching."""
from triage.state import TriageState


def replanner(state: TriageState) -> dict:
    step, rest = state["plan"][0], state["plan"][1:]
    return {"plan": rest,
            "next_step": rest[0]["agent"] if rest else "synthesize",
            "history": [f"replanner:escalate:{step['agent']}"]}