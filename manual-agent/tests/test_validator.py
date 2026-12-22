import pytest

from agent.errors import DecisionError
from agent.reasoning import parse_decision
from agent.validator import validate_decision


def test_valid_lookup():
    validate_decision({"action": "lookup_refactoring", "arguments": {"name": "move-method"}})


@pytest.mark.parametrize(
    "decision",
    [
        {"action": "delete_files", "arguments": {}},
        {"action": ["finish"], "arguments": {}},
        {"action": "lookup_refactoring", "arguments": {}},
        {"action": "lookup_refactoring", "arguments": {"name": 42}},
        {"action": "lookup_refactoring", "arguments": {"name": "   "}},
        {"action": "lookup_refactoring", "arguments": {"name": "a", "path": "/"}},
        {"action": "finish"},
    ],
)
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)


@pytest.mark.parametrize("text", ["not json", None, "[1, 2]"])
def test_invalid_json(text):
    with pytest.raises(DecisionError):
        parse_decision(text)