"""Long-term memory: PeTTa AtomSpace, saved to a text file between runs."""
import json
import os
import threading
from pathlib import Path

from petta import PeTTa

SEED = Path("data/knowledge.metta")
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