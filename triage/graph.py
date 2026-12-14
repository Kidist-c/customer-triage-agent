from langgraph.graph import END, START, StateGraph

from triage.state import TriageState
from triage.supervisor import intake, synthesize, triage_agent

# Temporary replies: the real agents arrive in Phase 4
STUB_REPLIES = {
    "billing": "We will check your bill.",
    "technical": "We will look into the technical problem.",
    "shipping": "We will check your delivery.",
    "complaint": "We are sorry to hear that.",
    "general": "Thank you for your question.",
}


def make_stub(name: str):
    def stub(state: TriageState) -> dict:
        return {"findings": [{"agent": name, "text": STUB_REPLIES[name]}]}
    return stub


def route(state: TriageState) -> str:
    return "general" if state["category"] == "unclear" else state["category"]


def build_graph():
    g = StateGraph(TriageState)
    g.add_node("intake", intake)
    g.add_node("triage", triage_agent)
    g.add_node("synthesize", synthesize)
    for name in STUB_REPLIES:
        g.add_node(name, make_stub(name))
        g.add_edge(name, "synthesize")

    g.add_edge(START, "intake")
    g.add_edge("intake", "triage")
    g.add_conditional_edges("triage", route, list(STUB_REPLIES))
    g.add_edge("synthesize", END)
    return g.compile()