from agent.errors import LLMError
from agent.loop import run_agent


def scripted(decisions):
    queue = iter(decisions)

    def decide(goal, observations, step, max_steps):
        item = next(queue)
        if isinstance(item, Exception):
            raise item
        return item

    return decide


def lookup(name):
    return {"action": "lookup_refactoring", "arguments": {"name": name}}


FINISH = {"action": "finish", "arguments": {"answer": "ok"}}


def test_lookup_then_finish():
    state = run_agent("Що таке Move Method?", decide=scripted([lookup("move-method"), FINISH]))
    assert state.stop_reason == "finish"
    assert state.llm_calls == 2
    assert state.observations[0].startswith("move-method:")


def test_stops_at_max_steps():
    def endless(goal, observations, step, max_steps):
        return lookup("extract-method")

    state = run_agent("Зациклитися", decide=endless, max_steps=4)
    assert state.stop_reason == "max_steps"
    assert state.step == 4


def test_invalid_action_becomes_observation():
    bad = {"action": "rm_rf", "arguments": {}}
    state = run_agent("Тест", decide=scripted([bad, FINISH]))
    assert state.observations[0].startswith("ERROR: unknown action")
    assert state.stop_reason == "finish"


def test_retry_counts_as_llm_call_but_not_step():
    decide = scripted([LLMError("429", transient=True), FINISH])
    state = run_agent("Тест", decide=decide, retry_delay=0)
    assert (state.step, state.llm_calls) == (1, 2)


def test_stops_at_max_llm_calls():
    def endless(goal, observations, step, max_steps):
        return lookup("extract-method")

    state = run_agent("Тест", decide=endless, max_llm_calls=2)
    assert state.stop_reason == "max_llm_calls"


def test_fatal_llm_error_stops_agent():
    state = run_agent("Тест", decide=scripted([LLMError("401")]))
    assert state.stop_reason == "llm_error"