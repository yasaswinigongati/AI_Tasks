import json
from types import SimpleNamespace

import pytest

import database
from classifier import classify


def fake_client(reply: str):
    """Stands in for the real LLM so tests need no key or internet."""
    message = SimpleNamespace(content=reply)
    response = SimpleNamespace(choices=[SimpleNamespace(message=message)])
    completions = SimpleNamespace(create=lambda **kwargs: response)
    return SimpleNamespace(chat=SimpleNamespace(completions=completions))


@pytest.mark.parametrize("complaint, category, priority", [
    ("Motor wiring is damaged", "Electrical", "High"),
    ("Conveyor belt is making noise", "Mechanical", "Medium"),
    ("Temperature sensor is not responding", "Sensor", "Medium"),
    ("Something is wrong with the machine", "Unknown", "Medium"),
    ("Slight scratch on the label", "Unknown", "Low"),
])
def test_rules(complaint, category, priority):
    result = classify(complaint)
    assert (result.category.value, result.priority.value) == (category, priority)


def test_valid_llm_reply_is_used():
    reply = json.dumps({"category": "Sensor", "priority": "Low", "reason": "x"})
    assert classify("odd value", fake_client(reply)).classified_by == "llm"


@pytest.mark.parametrize("reply", [
    "not json",
    '{"category": "Plumbing", "priority": "Urgent", "reason": "x"}',
])
def test_bad_llm_reply_falls_back_to_rules(reply):
    assert classify("belt noise", fake_client(reply)).classified_by == "rules"


def test_empty_complaint_is_rejected():
    with pytest.raises(ValueError):
        classify("   ")


def test_save_and_fetch(tmp_path):
    db = tmp_path / "test.db"
    database.save(classify("Pump is leaking'); DROP TABLE x;--"), db)
    rows = database.fetch_all(db)
    assert len(rows) == 1 and rows[0]["category"] == "Mechanical"
