"""A specialist is an ordered list of strategies. Each returns (status, text)."""
import os
from triage.state import TriageState


class ToolError(Exception):
    pass


def check_fault(state: TriageState, tool: str) -> str | None:
    """Break a tool on purpose, for tests and evaluation."""
    fault = state.get("faults", {}).get(tool)
    if fault == "error":
        raise ToolError(f"{tool} unavailable")
    return fault          # "empty" or None


def run_step(state: TriageState, agent: str, strategies: list) -> dict:
    if os.environ.get("CRASH_AT") == agent:
        os._exit(1)                           # demo: kill the process mid-run
    step = state["plan"][0]
    name, func = strategies[step["strategy"]]
    try:
        if check_fault(state, f"{agent}.{name}") == "empty":
            status, text = "empty", ""
        else:
            status, text = func(state)
    except ToolError as exc:
        status, text = "error", str(exc)
    return {
        "findings": [{"agent": agent, "strategy": name, "status": status, "text": text}],
        "history": [f"{agent}:{name}:{status}"],
    }