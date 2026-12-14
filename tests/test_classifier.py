import pytest

from triage.classifier import classify


@pytest.mark.parametrize("message, categories, urgency", [
    ("I was charged twice this month", ["billing"], "normal"),
    ("The app crashes when I open it", ["technical"], "normal"),
    ("What are your opening hours?", ["general"], "normal"),
    ("This is unacceptable, worst service ever", ["complaint"], "normal"),
    ("My refund failed with an error", ["billing", "technical"], "normal"),
    ("I can't log in to pay my invoice", ["technical", "billing"], "normal"),
    ("Where is my parcel?", ["shipping"], "normal"),
    ("URGENT: the app crashes", ["technical"], "high"),
    ("Help, it is not working", ["unclear"], "normal"),
    ("I don't want a refund, the app just crashes", ["technical"], "normal"),
])
def test_classify(message, categories, urgency):
    result = classify(message)
    assert result["categories"] == categories
    assert result["category"] == categories[0]
    assert result["urgency"] == urgency