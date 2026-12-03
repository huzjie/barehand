"""One turn: assemble context, ask, execute, meter, decide."""
from ..core.types import MeterReading, Turn
from ..tools.parser import extract_done, parse_calls
from ..tools import interpreter
from ..prompt.budget_hint import hint_for
from . import stop as stop_mod


def one_turn(session, provider):
    state = session.state
    turn_index = state.turn_count + 1
    meter_line = state.readings[-1].line() if state.readings else ""
    hints = hint_for(state.readings[-1] if state.readings else None, session.task_kind_hint())
    context, context_tokens = session.view.build(session.system_prompt, meter_line, hints)
    state.context_tokens = context_tokens

    request = session.build_request(context, context_tokens, turn_index)
    session.hooks.emit("before_call", request=request, turn=turn_index)
    completion = provider.complete(request)
    session.hooks.emit("after_call", completion=completion, turn=turn_index)

    calls = list(completion.tool_calls) or parse_calls(completion.text, allow_multiple=False)
    usage = completion.usage
    usage.prompt_tokens = usage.prompt_tokens or context_tokens
    turn_cost = session.cost_model.turn_cost(usage)

    turn = Turn(index=turn_index, text=completion.text, calls=calls,
                usage=usage, cost=turn_cost,
                elapsed=session.timer.elapsed())
    if session.store is not None:
        session.store.append(turn)

    results = []
    if calls and not completion.finished:
        results = session.execute(calls)
        turn.results = results
        if session.store is not None:
            session.persist_turn(turn)
            if session.policy.get("editable_history") and session.editor is not None:
                session.auto_maintain(turn, results)

    reading = MeterReading(
        turn=turn_index,
        context_tokens=context_tokens,
        prompt_tokens=usage.prompt_tokens,
        completion_tokens=usage.completion_tokens,
        turn_cost=turn_cost,
        cumulative_cost=session.cost_model.cumulative,
        elapsed=session.timer.elapsed(),
        budget=session.budget,
    )
    turn.meter = reading
    state.turns.append(turn)
    state.readings.append(reading)
    state.cost = reading.cumulative_cost
    if session.show_meter:
        session.emit_meter(reading)

    evidence = extract_done(completion.text)
    blocked = interpreter.blocked_reason(results) if results else ""
    reason = stop_mod.decide(state, session.guard, reading, evidence, blocked)
    if evidence is not None:
        state.done_evidence = evidence
    if blocked:
        state.blocked = blocked
    session.hooks.emit("turn", turn=turn, reading=reading, reason=reason)
    return reason
