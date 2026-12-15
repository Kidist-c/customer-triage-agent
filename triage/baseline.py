"""Fixed workflow: one category, the first-choice strategy, no replanning."""
from langgraph.graph import END, START, StateGraph

from triage.agents import MODULES
from triage.state import TriageState
from triage.supervisor import intake, synthesize, triage_agent


def one_step_plan(state: TriageState) -> dict:
    name = "general" if state["category"] == "unclear" else state["category"]
    return {"plan": [{"agent": name, "strategy": 0}], "next_step": name}


def build_baseline():
    g = StateGraph(TriageState)
    g.add_node("intake", intake)
    g.add_node("triage", triage_agent)
    g.add_node("route", one_step_plan)
    g.add_node("synthesize", synthesize)
    for name, module in MODULES.items():
        g.add_node(name, getattr(module, f"{name}_agent"))
        g.add_edge(name, "synthesize")
    g.add_edge(START, "intake")
    g.add_edge("intake", "triage")
    g.add_edge("triage", "route")
    g.add_conditional_edges("route", lambda s: s["next_step"], list(MODULES))
    g.add_edge("synthesize", END)
    return g.compile()