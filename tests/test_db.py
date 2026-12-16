from triage import db
from triage.graph import build_graph


def tickets():
    with db.connect() as c:
        return c.execute("SELECT inquiry_id, reason FROM tickets").fetchall()


def test_duplicate_charge_found_and_ticket_opened():
    out = build_graph().invoke({"inquiry_id": "T1", "customer_id": "C001",
                                "message": "I was charged twice"})
    assert "duplicate charge" in out["response"]
    assert tickets() == [("T1", "duplicate_charge")]


def test_no_duplicate_for_other_customer():
    out = build_graph().invoke({"inquiry_id": "T2", "customer_id": "C002",
                                "message": "I was charged twice"})
    assert "no duplicate" in out["response"]


def test_repeating_a_run_does_not_duplicate_tickets():
    ask = {"inquiry_id": "T3", "customer_id": "C001", "message": "I was charged twice"}
    build_graph().invoke(ask); build_graph().invoke(ask)
    assert len(tickets()) == 1

def test_refund_time_comes_from_the_customer_plan():
    out = build_graph().invoke({"inquiry_id": "T4", "customer_id": "C001",
                                "message": "I was charged twice"})
    assert "premium plan" in out["response"] and "2 working days" in out["response"]