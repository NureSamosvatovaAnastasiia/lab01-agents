
from agent.reasoning import generate


def one_shot_answer(goal: str) -> str:
    return generate(goal) or ""