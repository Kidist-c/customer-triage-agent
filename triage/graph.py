from langgraph.graph import END, START, StateGraph

from triage.state import TriageState
from triage.supervisor import intake, synthesize, triage_agent


def billing_stub(state: TriageState) -> dict:
    # Temporary: replaced by the real Billing Agent in Phase 4
    return {"findings": [{"agent": "billing", "text": "We will check your bill."}]}


def build_graph():
    g = StateGraph(TriageState)
    g.add_node("intake", intake)
    g.add_node("triage", triage_agent)
    g.add_node("billing", billing_stub)
    g.add_node("synthesize", synthesize)

    g.add_edge(START, "intake")
    g.add_edge("intake", "triage")
    g.add_edge("triage", "billing")
    g.add_edge("billing", "synthesize")
    g.add_edge("synthesize", END)
    return g.compile()