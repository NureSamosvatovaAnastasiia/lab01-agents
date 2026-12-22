import argparse
import json
import time
from datetime import datetime
from pathlib import Path

from agent.errors import LLMError
from agent.loop import MAX_LLM_CALLS, MAX_STEPS, run_agent
from agent.reasoning import MODEL
from agent.state import AgentState
from baseline import one_shot_answer


def save_trace(state: AgentState, seconds: float) -> Path:
    folder = Path("traces")
    folder.mkdir(exist_ok=True)
    path = folder / f"trace_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
    payload = {
        "goal": state.goal,
        "model": MODEL,
        "stop_reason": state.stop_reason,
        "steps": state.step,
        "llm_calls": state.llm_calls,
        "seconds": round(seconds, 2),
        "final_answer": state.final_answer,
        "trace": state.trace,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Мінімальний AI-агент (ЛР 1)")
    parser.add_argument("goal", help="мета агента в лапках")
    parser.add_argument("--mode", choices=["agent", "oneshot"], default="agent")
    parser.add_argument("--max-steps", type=int, default=MAX_STEPS)
    parser.add_argument("--max-llm-calls", type=int, default=MAX_LLM_CALLS)
    args = parser.parse_args()

    started = time.perf_counter()
    if args.mode == "oneshot":
        try:
            print(one_shot_answer(args.goal))
        except LLMError as exc:
            raise SystemExit(f"Помилка: {exc}") from exc
        print(f"\n[one-shot] LLM calls: 1, time: {time.perf_counter() - started:.2f} s")
        return

    state = run_agent(args.goal, max_steps=args.max_steps, max_llm_calls=args.max_llm_calls)
    seconds = time.perf_counter() - started
    print("\nFINAL ANSWER:\n" + (state.final_answer or ""))
    print(
        f"\n[agent] steps: {state.step}, LLM calls: {state.llm_calls}, "
        f"stop: {state.stop_reason}, time: {seconds:.2f} s"
    )
    print(f"trace saved: {save_trace(state, seconds)}")


if __name__ == "__main__":
    main()