import os
import subprocess
import sys

from triage import memory


def test_reads_seed_knowledge():
    assert "3 to 5" in memory.recall("policy", "shipping")[0]


def test_history_saved_once_and_quoted():
    note = 'bad ") !(add-atom &kb (evil))\nline two'
    memory.remember_history("C900", note)
    memory.remember_history("C900", note)
    assert memory.history("C900") == [note]
    assert len(memory.SAVED.read_text(encoding="utf-8").splitlines()) == 1


def test_history_reloads_in_a_new_process():
    memory.remember_history("C901", "crash on start")
    out = subprocess.run(
        [sys.executable, "-c", "from triage import memory; print(memory.history('C901'))"],
        env={**os.environ, "TRIAGE_MEMORY": str(memory.SAVED)},
        capture_output=True, text=True, check=True).stdout
    assert "crash on start" in out

def test_second_contact_uses_history(tmp_path):
    from triage.graph import build_graph
    who = tmp_path.name        # memory is shared by all tests in one run
    ask = {"customer_id": who, "message": "Where is my parcel?"}
    first = build_graph().invoke(ask)["response"]
    second = build_graph().invoke(ask)["response"]
    assert "before" not in first and "before" in second