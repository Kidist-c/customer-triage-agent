import sqlite3

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver

from triage import db
from triage.agents import billing
from triage.graph import build_graph


def test_resume_after_crash(tmp_path, monkeypatch):
    path = tmp_path / "ck.db"
    config = {"configurable": {"thread_id": "T1"}}
    state = {"inquiry_id": "T1", "customer_id": "C001", "message": "I was charged twice"}

    def crash(_state):
        raise RuntimeError("process died")

    with monkeypatch.context() as m:          # undone when the block ends
        m.setattr(billing, "billing_agent", crash)
        app = build_graph(SqliteSaver(sqlite3.connect(path, check_same_thread=False)))
        with pytest.raises(RuntimeError):
            app.invoke(state, config)

    app = build_graph(SqliteSaver(sqlite3.connect(path, check_same_thread=False)))
    assert app.get_state(config).next == ("billing",)
    nodes = [n for u in app.stream(None, config, stream_mode="updates") for n in u]
    assert nodes[0] == "billing" and "triage" not in nodes
    with db.connect() as c:
        assert c.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 1