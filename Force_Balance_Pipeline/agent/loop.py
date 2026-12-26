"""The function-calling loop: one decision per incident (doc 06 "Runtime", "Constraint layer", "ETA", "Failure handling").

decide() sends the context to the model, answers its tool calls, checks every deploy against the constraint layer and returns a
Decision. The history is replayed exactly as the model produced it (every part, in order, thought parts and thoughtSignature
fields included) because Gemini 3 validates signatures on the current turn; the loop works whether signatures are present or not.
It raises GeminiUnavailable or BudgetExhausted, in which case the caller leaves the incident unprocessed and writes nothing.
"""
from dataclasses import dataclass, field

from agent.budget import BudgetExhausted, CallBudget  # noqa: F401  (re-exported)
from agent.constraints import check_deploy, forced_stand_down
from agent.context import constraint_inputs
from agent.distance import party_eta_hours
from agent.gemini import ModelBlocked
from agent.prompt import build_user_message
from agent.tools import MAX_RATIONALE_CHARS

MAX_RETRIES = 2
MAX_NUDGES = 1
MAX_MODEL_CALLS_PER_INCIDENT = 6
PRICE_INPUT_PER_M = 0.25
PRICE_OUTPUT_PER_M = 1.50              # thought tokens are billed as output
NUDGE = "Call exactly one of deploy or stand_down now."

INFO_TOOLS = ("get_disturbance_context", "list_available_jedi", "list_available_starships")


@dataclass
class Decision:
    decision: str
    jedi_ids: list = field(default_factory=list)
    starship_id: "str | None" = None
    eta_hours: "float | None" = None
    rationale: str = ""
    guardrail_overrides: list = field(default_factory=list)
    model: "str | None" = None
    decision_latency_ms: "int | None" = None
    model_calls: int = 0
    prompt_tokens: int = 0
    output_tokens: int = 0
    thought_tokens: int = 0
    cost_usd: float = 0.0


def _valid_rationale(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= MAX_RATIONALE_CHARS


def _function_calls(content):
    parts = content.get("parts") if isinstance(content, dict) else None
    return [p["functionCall"] for p in (parts or []) if isinstance(p, dict) and isinstance(p.get("functionCall"), dict)]


def _count(usage, key):
    value = usage.get(key) if isinstance(usage, dict) else None
    return value if isinstance(value, int) and not isinstance(value, bool) else 0


def _build_decision(kind, *, model, stats, overrides, rationale=None, reason=None, jedi_ids=(), starship_id=None, eta=None):
    if reason is not None:
        overrides.append({"proposal": None, "reasons": [reason]})
        if rationale is None:
            rationale = f"Stand-down by the agent loop: {reason}."
    cost = (stats["prompt"] * PRICE_INPUT_PER_M
            + (stats["output"] + stats["thought"]) * PRICE_OUTPUT_PER_M) / 1e6
    return Decision(
        kind, jedi_ids=list(jedi_ids), starship_id=starship_id, eta_hours=eta, rationale=rationale,
        guardrail_overrides=overrides, model=model, decision_latency_ms=int(round(stats["seconds"] * 1000)),
        model_calls=stats["calls"], prompt_tokens=stats["prompt"], output_tokens=stats["output"],
        thought_tokens=stats["thought"], cost_usd=cost,
    )


def _evaluate_tool_call(call, context, incident, jedi_by_id, ships_by_id, state, accepted, overrides):
    """Evaluate one model functionCall; returns (response_dict, accepted, rejected)."""
    name = call.get("name")
    args = call.get("args") if isinstance(call.get("args"), dict) else {}
    if accepted is not None and name not in INFO_TOOLS:
        return {"accepted": False, "reasons": ["one_decision_per_turn"]}, accepted, False
    if name == "get_disturbance_context":
        return {k: v for k, v in context.items() if k not in ("available_jedi", "available_starships")}, accepted, False
    if name == "list_available_jedi":
        return {"jedi": context["available_jedi"]}, accepted, False
    if name == "list_available_starships":
        return {"starships": context["available_starships"]}, accepted, False
    if name == "deploy":
        jedi_ids, starship_id, rationale = args.get("jedi_ids"), args.get("starship_id"), args.get("rationale")
        invalid = (not isinstance(jedi_ids, list) or not all(isinstance(j, str) for j in jedi_ids)
                   or not isinstance(starship_id, str) or not _valid_rationale(rationale))
        reasons = ["invalid_arguments"] if invalid else check_deploy(
            incident, jedi_ids, starship_id, jedi_by_id, ships_by_id, state)
        if reasons:
            overrides.append({"proposal": args, "reasons": reasons})
            return {"accepted": False, "reasons": reasons}, accepted, True
        return {"accepted": True}, ("deploy", jedi_ids, starship_id, rationale.strip()), False
    if name == "stand_down":
        if _valid_rationale(args.get("rationale")):
            return {"accepted": True}, ("stand_down", [], None, args["rationale"].strip()), False
        overrides.append({"proposal": args, "reasons": ["invalid_arguments"]})
        return {"accepted": False, "reasons": ["invalid_arguments"]}, accepted, True
    overrides.append({"proposal": {"name": name}, "reasons": ["unknown_tool"]})
    return {"accepted": False, "reasons": ["unknown_tool"]}, accepted, True


def _process_turn_calls(function_calls, context, incident, jedi_by_id, ships_by_id, state, overrides):
    """Evaluate all tool calls in one model turn; returns (response_parts, accepted, rejections)."""
    accepted = None
    rejections = 0
    parts = []
    for call in function_calls:
        answer, accepted, rejected = _evaluate_tool_call(
            call, context, incident, jedi_by_id, ships_by_id, state, accepted, overrides)
        if rejected:
            rejections += 1
        part = {"functionResponse": {"name": call.get("name"), "response": answer}}
        if "id" in call:
            part["functionResponse"]["id"] = call["id"]
        parts.append(part)
    return parts, accepted, rejections


def decide(context, client, budget, *, monotonic):
    incident, jedi_by_id, ships_by_id, state = constraint_inputs(context)

    forced = forced_stand_down(incident)
    if forced is not None:
        return Decision("stand_down", rationale=f"Forced stand-down by the constraint layer: {forced}.",
                        guardrail_overrides=[{"proposal": None, "reasons": [forced]}])

    contents = [{"role": "user", "parts": [{"text": build_user_message(context)}]}]
    overrides = []
    nudges = rejections = 0
    stats = {"seconds": 0.0, "calls": 0, "prompt": 0, "output": 0, "thought": 0}

    while True:
        if budget.spent:
            raise BudgetExhausted(f"the run's model-call budget of {budget.limit} is spent")
        if stats["calls"] >= MAX_MODEL_CALLS_PER_INCIDENT:
            return _build_decision("stand_down", model=client.model, stats=stats, overrides=overrides, reason="agent_no_decision")
        stats["calls"] += 1
        started = monotonic()
        try:
            response = client.generate(contents)
        except ModelBlocked:
            stats["seconds"] += monotonic() - started
            return _build_decision("stand_down", model=client.model, stats=stats, overrides=overrides,
                                   rationale="The model declined to assess this input.", reason="blocked_by_model")
        stats["seconds"] += monotonic() - started
        usage = response.get("usageMetadata")
        stats["prompt"] += _count(usage, "promptTokenCount")
        stats["output"] += _count(usage, "candidatesTokenCount")
        stats["thought"] += _count(usage, "thoughtsTokenCount")

        content = response["candidates"][0]["content"]
        contents.append(content)                     # exactly as received: never rebuilt or filtered
        function_calls = _function_calls(content)

        if not function_calls:
            if nudges < MAX_NUDGES:
                nudges += 1
                contents.append({"role": "user", "parts": [{"text": NUDGE}]})
                continue
            return _build_decision("stand_down", model=client.model, stats=stats, overrides=overrides, reason="agent_no_decision")

        parts, accepted, turn_rejections = _process_turn_calls(
            function_calls, context, incident, jedi_by_id, ships_by_id, state, overrides)
        rejections += turn_rejections

        if accepted is not None:
            kind, jedi_ids, starship_id, rationale = accepted
            if kind == "stand_down":
                return _build_decision("stand_down", model=client.model, stats=stats, overrides=overrides, rationale=rationale)
            eta = party_eta_hours([jedi_by_id[j].homeworld_region for j in jedi_ids], incident.region,
                                  ships_by_id[starship_id].hyperdrive_rating)
            return _build_decision("deploy", model=client.model, stats=stats, overrides=overrides,
                                   rationale=rationale, jedi_ids=jedi_ids, starship_id=starship_id, eta=eta)
        if rejections > MAX_RETRIES:
            return _build_decision("stand_down", model=client.model, stats=stats, overrides=overrides,
                                   reason="agent_exhausted_retries")
        contents.append({"role": "user", "parts": parts})
