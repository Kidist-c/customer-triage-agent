import operator
from typing import Annotated, TypedDict


class TriageState(TypedDict, total=False):
    # input
    inquiry_id: str
    customer_id: str
    message: str
    faults: dict              # test-only: {"billing.ledger": "error"}
    # triage
    category: str             # primary category
    categories: list[str]     # every category found
    urgency: str              # "normal" | "high"
    # coordination
    plan: list[dict]          # [{"agent": "billing", "strategy": 0}]
    next_step: str
    replans: int
    # results
    findings: Annotated[list[dict], operator.add]
    history: Annotated[list[str], operator.add]
    action: str
    response: str