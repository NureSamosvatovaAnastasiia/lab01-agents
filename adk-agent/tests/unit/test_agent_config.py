# ruff: noqa: RUF001, RUF002, RUF003, RUF100
"""Перевірка конфігурації агента без звернень до моделі."""

from app.agent import INSTRUCTION, root_agent


def test_tools_are_whitelisted():
    names = {tool.__name__ for tool in root_agent.tools}
    assert names == {"lookup_refactoring", "get_inverse_refactoring"}


def test_instruction_has_required_sections():
    for section in ("ROLE", "PURPOSE", "LANGUAGE", "BEHAVIOR RULES", "LIMITATIONS"):
        assert section in INSTRUCTION
