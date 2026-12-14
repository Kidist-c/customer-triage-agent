from triage.graph import build_graph


def test_graph_runs_end_to_end():
    out = build_graph().invoke({"message": "  I was charged twice  "})
    assert out["message"] == "I was charged twice"
    assert out["action"] == "auto_reply"
    assert out["response"] == "We will check your bill."