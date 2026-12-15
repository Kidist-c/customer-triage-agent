from langgraph.graph import END, START, StateGraph

from triage.agents import MODULES
from triage.replanner import replanner
from triage.state import TriageState
from triage.supervisor import intake, save_memory, supervisor, synthesize, triage_agent


def build_graph(checkpointer=None):
    g = StateGraph(TriageState)
    g.add_node("intake", intake)
    g.add_node("triage", triage_agent)
    g.add_node("supervisor", supervisor)
    g.add_node("replan", replanner)
    g.add_node("synthesize", synthesize)
    g.add_node("save_memory", save_memory)
    for name, module in MODULES.items():
        g.add_node(name, getattr(module, f"{name}_agent"))
        g.add_edge(name, "supervisor")        # specialists report back

    g.add_edge(START, "intake")
    g.add_edge("intake", "triage")
    g.add_edge("triage", "supervisor")
    g.add_conditional_edges("supervisor", lambda s: s["next_step"],
                            [*MODULES, "replan", "synthesize"])
    g.add_conditional_edges("replan", lambda s: s["next_step"], [*MODULES, "synthesize"])
    g.add_edge("synthesize", "save_memory")
    g.add_edge("save_memory", END)
    return g.compile(checkpointer=checkpointer)