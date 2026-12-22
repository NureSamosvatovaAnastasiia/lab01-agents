
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from .errors import DecisionError, LLMError

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

AGENT_INSTRUCTION = """
You are the decision component of a small educational AI agent about
refactoring techniques. You do not chat. On every call you choose exactly one action.

Available actions:
1. lookup_refactoring
   Use it when verified information about one refactoring technique is needed.
   Arguments: {"name": string}, e.g. "extract-method", "move-method".
2. get_inverse_refactoring
   Use it when the goal asks which refactoring reverses or undoes another one.
   Arguments: {"name": string}
3. finish
   Use it when the verified observations are enough to reach the goal,
   or when the environment reported that the information does not exist.
   Arguments: {"answer": string}, the final answer in Ukrainian.

Return valid JSON only:
{"action": "lookup_refactoring | get_inverse_refactoring | finish",
 "arguments": {...},
 "decision_summary": "one short sentence: why this action"}

Rules:
- Statements about specific refactorings must use only facts from VERIFIED OBSERVATIONS.
- Look up every refactoring named in the goal, one per step, before finishing.
- If an observation starts with NOT_FOUND, say that verified data is missing; do not invent it.
- If an observation starts with ERROR, fix your previous decision.
- Do not repeat an action with the same argument.
- A general question that names no specific refactoring: finish at once with a short answer.
- decision_summary is one sentence; do not reveal hidden chain-of-thought.

"""

_client: genai.Client | None = None
USAGE = {"total_tokens": 0} 


def get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def build_observation(goal: str, observations: list[str], step: int, max_steps: int) -> str:
    known = "\n".join(f"- {item}" for item in observations) or "None yet."
    return (
        f"GOAL:\n{goal}\n\n"
        f"CURRENT STEP: {step} of {max_steps}\n\n"
        f"VERIFIED OBSERVATIONS:\n{known}\n\n"
        "AVAILABLE ACTIONS: lookup_refactoring, get_inverse_refactoring, finish\n"
        "Choose the next action."
    )


def parse_decision(text: str | None) -> dict:
    try:
        decision = json.loads(text)
    except (json.JSONDecodeError, TypeError) as exc:
        raise DecisionError(f"invalid JSON from model: {exc}") from exc
    if not isinstance(decision, dict):
        raise DecisionError("decision must be a JSON object")
    return decision


def generate(prompt: str, config: types.GenerateContentConfig | None = None) -> str | None:
    try:
        response = get_client().models.generate_content(
            model=MODEL, contents=prompt, config=config
        )
    except genai_errors.APIError as exc:
        transient = exc.code in {429, 500, 502, 503, 504}
        raise LLMError(f"Gemini API error {exc.code}: {exc.message}", transient) from exc
    except Exception as exc:  
        kind = type(exc).__name__
        transient = "Connect" in kind or "Timeout" in kind
        raise LLMError(f"{kind}: {exc}", transient) from exc
    usage = response.usage_metadata
    if usage and usage.total_token_count:
        USAGE["total_tokens"] += usage.total_token_count
    return response.text


def get_decision(goal: str, observations: list[str], step: int, max_steps: int) -> dict:
    prompt = build_observation(goal, observations, step, max_steps)
    config = types.GenerateContentConfig(
        system_instruction=AGENT_INSTRUCTION,
        response_mime_type="application/json",
    )
    return parse_decision(generate(prompt, config))