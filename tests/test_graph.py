import pytest

from triage.graph import build_graph


@pytest.mark.parametrize("message, node", [
    ("I was charged twice this month", "billing"),
    ("The app crashes when I open it", "technical"),
    ("Where is my parcel?", "shipping"),
    ("This is unacceptable, worst service ever", "complaint"),
    ("What are your opening hours?", "general"),
    ("Help, it is not working", "general"),
])
def test_routes_to_the_right_node(message, node):
    updates = build_graph().stream({"message": message}, stream_mode="updates")
    path = [name for update in updates for name in update]
    assert path == ["intake", "triage", node, "synthesize"]