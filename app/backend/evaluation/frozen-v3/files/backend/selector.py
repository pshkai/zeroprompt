"""Local illustrative selection policy; never executes model/provider requests."""
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
import json
from profile_registry import POLICY, TASKS, validate_registry, verify_release

VERSION = "selector-1.0"
WEIGHTS = {
    "quality": (Decimal(".92"), Decimal(".04"), Decimal(".04")),
    "balanced": (Decimal(".65"), Decimal(".23"), Decimal(".12")),
    "economy": (Decimal(".28"), Decimal(".65"), Decimal(".07")),
}
CONSTRAINT_KEYS = {"budget_usd", "output_tokens", "allowed_models", "allowed_providers",
                   "manual_model", "origin_preference"}


def decimal_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError(name + " must be a numeric value.")
    result = Decimal(str(value))
    if not result.is_finite() or result < 0:
        raise ValueError(name + " must be finite and nonnegative.")
    return result


def validate_options(constraints, priority):
    if not isinstance(priority, str) or priority not in WEIGHTS:
        raise ValueError("priority must be quality, balanced or economy.")
    if not isinstance(constraints, dict):
        raise ValueError("constraints must be an object.")
    if set(constraints) - CONSTRAINT_KEYS:
        raise ValueError("Unknown constraint fields: " + ", ".join(sorted(set(constraints) - CONSTRAINT_KEYS)))
    budget = decimal_number(constraints.get("budget_usd", Decimal(".05")), "budget_usd")
    output = constraints.get("output_tokens", 500)
    if type(output) is not int or not 1 <= output <= 32000:
        raise ValueError("output_tokens must be an integer between 1 and 32000.")
    origin = constraints.get("origin_preference", "all")
    if origin not in ("all", "us", "china"):
        raise ValueError("origin_preference must be all, us or china.")
    for name in ("allowed_models", "allowed_providers"):
        if name in constraints:
            values = constraints[name]
            if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
                raise ValueError(name + " must be a list of nonempty IDs.")
    manual = constraints.get("manual_model")
    if manual is not None and (not isinstance(manual, str) or not manual.strip()):
        raise ValueError("manual_model must be a nonempty ID or null.")
    return budget, output, origin, manual


def json_safe(value):
    """Exact decimals travel as JSON strings; classification scores remain floats."""
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [json_safe(v) for v in value]
    return value


def rank_key(row):
    return (-row["score"], row["estimated_cost_usd"], -row["task_fit"],
            row["modeled_latency_seconds"], row["id"])


def winner_rule(ranked):
    if len(ranked) == 1:
        return "only_eligible_candidate", None
    names = ["highest_weighted_score", "lower_estimated_cost", "higher_task_fit",
             "lower_modeled_latency", "stable_model_id"]
    for index, (a, b) in enumerate(zip(rank_key(ranked[0]), rank_key(ranked[1]))):
        if a != b:
            return names[index], None if index == 0 else names[index]
    raise ValueError("Duplicate ranking identity.")


def select_model(task, prompt, registry, constraints=None, priority="quality"):
    """Select using a backend-owned registry; returns exact, JSON-safe evidence."""
    if not isinstance(task, str) or task not in TASKS:
        raise ValueError("Unsupported task.")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 50000:
        raise ValueError("Provide a request between 1 and 50,000 characters.")
    constraints = {} if constraints is None else constraints
    budget, output, origin, manual = validate_options(constraints, priority)
    report = validate_registry(registry)
    metadata = registry if isinstance(registry, dict) else {}
    base = dict(policy_version=POLICY, profile_version=metadata.get("profile_version"),
                provenance=metadata.get("provenance"), priority=priority,
                mode="manual" if manual is not None else "auto", effective_task=task,
                selected_model=None, candidates=[], ranking=[], normalization=None,
                winning_rule=None, tie_break_rule=None,
                estimated_input_tokens=(len(prompt) + 3) // 4 + 100,
                reserved_output_tokens=output, budget_usd=budget,
                origin_preference=origin,
                weights=dict(zip(("fit", "affordability", "speed"), WEIGHTS[priority])),
                disclosure="Illustrative profiles and token estimates; no provider called or actual charge incurred.")
    if report["registry_errors"]:
        return json_safe(dict(base, status="configuration_error", errors=report["registry_errors"],
                              explanation="The profile registry is invalid; no model was selected."))
    models = registry["models"]
    ids = {m["id"] for m in models if isinstance(m, dict) and isinstance(m.get("id"), str)}
    allowed = constraints.get("allowed_models", sorted(ids))
    if any(i not in ids for i in allowed):
        raise ValueError("allowed_models contains an unknown ID.")
    if manual is not None and manual not in ids:
        raise ValueError("Unknown manual_model ID.")
    providers = constraints.get("allowed_providers")
    # Unknown provider IDs yield no eligible models, consistent with the existing filter.
    rows = []
    with localcontext() as context:
        context.prec = 28
        context.rounding = ROUND_HALF_EVEN
        for model, validation in zip(models, report["profiles"]):
            if not validation["valid"]:
                rows.append(dict(id=model.get("id") if isinstance(model, dict) and isinstance(model.get("id"), str) else None,
                                 eligible=False, reasons=["invalid_profile"],
                                 validation_errors=validation["errors"]))
                continue
            cost = (base["estimated_input_tokens"] * decimal_number(model["input_usd_per_million"], "input rate")
                    + output * decimal_number(model["output_usd_per_million"], "output rate")) / Decimal(1000000)
            reasons = []
            if model["id"] not in allowed:
                reasons.append("model_not_allowed")
            if providers is not None and model["provider"] not in providers:
                reasons.append("provider_not_allowed")
            if origin != "all" and model.get("origin") != origin:
                reasons.append("origin_not_allowed")
            if task not in model["tasks"]:
                reasons.append("unsupported_task")
            if base["estimated_input_tokens"] + output > model["context_tokens"]:
                reasons.append("context_limit")
            if cost > budget:
                reasons.append("estimated_budget_exceeded")
            rows.append(dict(id=model["id"], provider=model["provider"], origin=model.get("origin"),
                             eligible=not reasons, reasons=reasons,
                             task_fit=model["task_fit"].get(task), estimated_cost_usd=cost,
                             modeled_latency_seconds=decimal_number(model["modeled_latency_seconds"], "latency")))
        rows.sort(key=lambda row: (row["id"] or "", json.dumps(row.get("validation_errors", []))))
        base["candidates"] = rows
        eligible = [row for row in rows if row["eligible"]]
        base["eligible_models"] = sorted(row["id"] for row in eligible)
        if not report["usable_model_ids"]:
            return json_safe(dict(base, status="configuration_error",
                                  explanation="All candidate profiles are invalid; no model was selected."))
        if manual is not None:
            chosen = next((row for row in eligible if row["id"] == manual), None)
            if chosen is None:
                return json_safe(dict(base, status="manual_selection_blocked",
                                      explanation=f"Your manual choice {manual} failed the recorded checks. No substitute was selected."))
            return json_safe(dict(base, status="selected", selected_model=manual,
                                  winning_rule="user_manual_choice",
                                  explanation=f"You selected {manual}; it meets every constraint. Its estimated cost is ${chosen['estimated_cost_usd']} within ${budget}. No ranking selected this model. Profiles are illustrative; no provider was called."))
        if not eligible:
            return json_safe(dict(base, status="no_match",
                                  explanation="No valid candidate meets every constraint. Review the exclusions; no limits were changed."))
        minimum_cost = min(row["estimated_cost_usd"] for row in eligible)
        minimum_time = min(row["modeled_latency_seconds"] for row in eligible)
        base["normalization"] = dict(minimum_cost_usd=minimum_cost, minimum_latency_seconds=minimum_time)
        wq, wa, ws = WEIGHTS[priority]
        for row in eligible:
            cost = row["estimated_cost_usd"]
            affordability = (Decimal(100) if cost == 0 else Decimal(0)) if minimum_cost == 0 else Decimal(100) * minimum_cost / cost
            speed = Decimal(100) * minimum_time / row["modeled_latency_seconds"]
            contributions = dict(fit=wq * row["task_fit"], affordability=wa * affordability, speed=ws * speed)
            raw_score = sum(contributions.values(), Decimal(0))
            row.update(affordability=affordability, speed=speed, weighted_contributions=contributions,
                       raw_score=raw_score, score=raw_score.quantize(Decimal(".000000001")))
        ranked = sorted(eligible, key=rank_key)
        for position, row in enumerate(ranked, 1):
            row["rank"] = position
        rule, tie = winner_rule(ranked)
        winner = ranked[0]
        base["ranking"] = [row["id"] for row in ranked]
        explanation = (
            f"Auto selected {winner['id']} for {task} under the {priority} priority. "
            f"Its illustrative fit is {winner['task_fit']}/100, estimated cost is ${winner['estimated_cost_usd']} "
            f"within ${budget}, and modeled time is {winner['modeled_latency_seconds']} seconds. "
            f"Decision rule: {rule}; {len(eligible)} eligible candidate(s). "
            "Profiles are illustrative; no provider was called.")
        return json_safe(dict(base, status="selected", selected_model=winner["id"],
                              winning_rule=rule, tie_break_rule=tie, explanation=explanation))


def route_request(request, classifier=None, registry=None, catalog=False):
    """Full local pipeline. registry is a trusted in-process test/config argument."""
    from hybrid_router import Classifier
    if not isinstance(request, dict):
        raise ValueError("Request must be a JSON object.")
    if set(request) - {"prompt", "priority", "constraints", "task_override"}:
        raise ValueError("Unknown request fields; profiles and scores are backend-owned.")
    constraints = request.get("constraints", {})
    priority = request.get("priority", "quality")
    validate_options(constraints, priority)
    override = request.get("task_override")
    if override is not None and (not isinstance(override, str) or override not in TASKS):
        raise ValueError("task_override must be a supported task.")
    classifier = classifier or Classifier()
    classification = classifier.predict(request.get("prompt"))
    blocked = classification.get("reason_code") in ("unsupported_request", "multiple_tasks")
    task = None if blocked else override or classification["task"]
    result = dict(version=VERSION, policy_version=POLICY, classification=classification,
                  effective_task=task, task_source="scope_guard" if blocked else "explicit_override" if override else "classifier")
    if task is None:
        return dict(result, status="needs_clarification", selection=None, selected_model=None,
                    explanation=classification.get("clarification") or classification["reason"])
    manifest = None
    if registry is None:
        try:
            registry, manifest = verify_release(catalog=True) if catalog else verify_release()
        except (ValueError, TypeError, KeyError, OSError) as error:
            return dict(result, status="configuration_error", selection=None, selected_model=None,
                        explanation="Profile release validation failed: " + str(error))
    selection = select_model(task, request["prompt"], registry, constraints, priority)
    selection["task_source"] = result["task_source"]
    selection["release_sha256"] = manifest["sha256"] if manifest else None
    selection["release_verified"] = manifest is not None
    return dict(result, status=selection["status"], selected_model=selection["selected_model"],
                selection=selection, explanation=selection["explanation"])
