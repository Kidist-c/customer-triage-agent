"""Long-term memory: PeTTa AtomSpace, saved to a text file between runs."""
import json
import os
import threading
from pathlib import Path

from petta import PeTTa

SEED = Path("data/knowledge.metta")
RULES = Path("data/rules.metta")
SAVED = Path(os.environ.get("TRIAGE_MEMORY", "data/memory.metta"))
_lock = threading.Lock()      # LangGraph may run nodes on several threads
_engine = None


def _s(text: str) -> str:
    """Quote any text as a MeTTa string so it can never be run as code."""
    return json.dumps(text, ensure_ascii=False)


def _run(code: str) -> list[str]:
    return _engine.process_metta_string(code)

def _start():
    global _engine
    if _engine is None:
        _engine = PeTTa()
        for path in (SEED, SAVED):
            if path.exists():
                # split on "\n" only: customer text may contain other separators
                for atom in path.read_text(encoding="utf-8").split("\n"):
                    if atom.strip():
                        _run(f"!(add-atom &kb {atom})")
        for rule in RULES.read_text(encoding="utf-8").splitlines():
            if rule.strip():
                _run(rule.strip())            # a rule is run, not stored as data


def recall(relation: str, key: str) -> list[str]:
    """recall("policy", "billing") -> ["Duplicate charges are ..."]"""
    with _lock:
        _start()
        rows = _run(f"!(match &kb ({relation} {key} $v) $v)")
    return [json.loads(r, strict=False) for r in rows]


def remember_history(customer_id: str, note: str) -> None:
    atom = f"(history {_s(customer_id)} {_s(note)})"
    atom = atom.replace("\n", "\\n")          # one atom per line in the file
    with _lock:
        _start()
        if _run(f"!(match &kb {atom} found)"):
            return                            # add-atom would store a duplicate
        _run(f"!(add-atom &kb {atom})")
        with SAVED.open("a", encoding="utf-8") as f:
            f.write(atom + "\n")


def history(customer_id: str) -> list[str]:
    return recall("history", _s(customer_id))
def refund_terms(customer_id: str):
    """Two hops: customer -> plan -> refund days. Returns ("premium", 2) or None."""
    with _lock:
        _start()
        rows = _run(f"!(refund-terms {_s(customer_id)})")
    if not rows:
        return None
    plan, days = rows[0].strip("()").split()
    return plan, int(days)


def known_fix(message: str):
    """Two hops: symptom word in the message -> issue -> fix. Returns text or None."""
    text = message.lower()
    with _lock:
        _start()
        for raw in _run("!(match &kb (symptom $w $i) $w)"):
            word = json.loads(raw)
            if word in text:
                fixes = _run(f"!(fix-for {_s(word)})")
                if fixes:
                    return json.loads(fixes[0], strict=False)
    return None