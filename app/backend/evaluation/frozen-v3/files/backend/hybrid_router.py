"""Local TF-IDF/softmax classifier and hard constraints. Standard library only."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
from scope_guard import check_scope

ROOT = Path(__file__).resolve().parent
LABELS = ["writing", "summarization", "reasoning", "coding"]
VERSION = "hybrid-0.1"


def instruction(text):
    # Optional explicit boundary for data to summarize; not a security boundary.
    return re.split(r"\bSOURCE\s*:", text, maxsplit=1, flags=re.I)[0].strip()


def features(text):
    words = re.findall(r"[a-z]+(?:'[a-z]+)?|\d+", instruction(text).lower())
    return words + [a + " " + b for a, b in zip(words, words[1:])]


def vector(text, vocabulary, idf):
    counts = Counter(features(text))
    values = {vocabulary[t]: (1 + math.log(n)) * idf[vocabulary[t]]
              for t, n in counts.items() if t in vocabulary}
    norm = math.sqrt(sum(v * v for v in values.values())) or 1
    return {i: v / norm for i, v in values.items()}


def softmax(logits):
    exps = [math.exp(v - max(logits)) for v in logits]
    return [v / sum(exps) for v in exps]


def train(source=ROOT / "data/training.json", destination=ROOT / "model.json"):
    raw = source.read_bytes()
    rows = json.loads(raw)["examples"]
    if set(r["label"] for r in rows) != set(LABELS):
        raise ValueError("Training data must contain all four supported labels.")
    if len({r["text"].strip().lower() for r in rows}) != len(rows):
        raise ValueError("Duplicate training requests are not allowed.")
    df = Counter(t for r in rows for t in set(features(r["text"])))
    vocab = {word: i for i, word in enumerate(sorted(df))}
    idf = [math.log((1 + len(rows)) / (1 + df[w])) + 1 for w in vocab]
    samples = [(vector(r["text"], vocab, idf), LABELS.index(r["label"])) for r in rows]
    weights = [[0.0] * len(vocab) for _ in LABELS]
    bias = [0.0] * len(LABELS)
    # Deterministic full-batch multinomial logistic regression.
    epochs, rate, regularization = 600, 1.5, 0.001
    for _ in range(epochs):
        grad = [[0.0] * len(vocab) for _ in LABELS]
        gb = [0.0] * len(LABELS)
        for x, y in samples:
            probabilities = softmax([bias[k] + sum(weights[k][j] * v for j, v in x.items())
                                     for k in range(len(LABELS))])
            for k in range(len(LABELS)):
                error = (probabilities[k] - (k == y)) / len(samples)
                gb[k] += error
                for j, v in x.items():
                    grad[k][j] += error * v
        for k in range(len(LABELS)):
            bias[k] -= rate * gb[k]
            for j in range(len(vocab)):
                weights[k][j] -= rate * (grad[k][j] + regularization * weights[k][j])
    model = dict(version=VERSION, labels=LABELS, vocabulary=vocab, idf=idf,
                 weights=weights, bias=bias, training_sha256=hashlib.sha256(raw).hexdigest(),
                 training_count=len(rows), algorithm="TF-IDF + multinomial logistic regression",
                 hyperparameters=dict(epochs=epochs, learning_rate=rate, l2=regularization),
                 thresholds=dict(min_score=0.45, min_margin=0.15))
    destination.write_text(json.dumps(model, indent=2), encoding="utf-8")
    return model


class Classifier:
    def __init__(self, path=ROOT / "model.json"):
        self.model = json.loads(path.read_text(encoding="utf-8"))

    def predict(self, text):
        if not isinstance(text, str) or not text.strip() or len(text) > 50000:
            raise ValueError("Provide a non-empty English request of at most 50,000 characters.")
        scope = check_scope(text)
        if scope:
            return scope
        m = self.model
        x = vector(text, m["vocabulary"], m["idf"])
        if not x:
            return dict(status="needs_clarification", task=None, scores={},
                        reason="No known vocabulary in the instruction.", features=[],
                        reason_code="unknown_vocabulary",
                        clarification="Please describe one supported task in English.")
        probabilities = softmax([m["bias"][k] + sum(m["weights"][k][j] * v for j, v in x.items())
                                 for k in range(len(m["labels"]))])
        order = sorted(range(len(probabilities)), key=lambda k: probabilities[k], reverse=True)
        top, second = order[:2]
        accepted = (probabilities[top] >= m["thresholds"]["min_score"]
                    and probabilities[top] - probabilities[second] >= m["thresholds"]["min_margin"])
        reverse = {i: word for word, i in m["vocabulary"].items()}
        # Contrast contributions explain top versus runner-up, not causal reasoning.
        contributions = sorted(((reverse[j], v * (m["weights"][top][j] - m["weights"][second][j]))
                                for j, v in x.items()), key=lambda pair: pair[1], reverse=True)
        return dict(status="classified" if accepted else "needs_clarification",
                    task=m["labels"][top] if accepted else None,
                    suggested_task=m["labels"][top],
                    scores=dict(zip(m["labels"], probabilities)),
                    margin=probabilities[top] - probabilities[second],
                    reason="Learned task classification." if accepted else "Score or separation is too low; clarify the main task.",
                    features=[dict(term=t, contribution=v) for t, v in contributions[:6]],
                    reason_code="learned_classification" if accepted else "uncertain_classification",
                    clarification=None if accepted else "Please clarify the main task: writing, summarization, reasoning or coding.",
                    score_note="Uncalibrated model scores, not guarantees of correctness.")


def finite_number(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < minimum:
        raise ValueError(name + " must be a finite nonnegative number.")
    return value


def filter_candidates(task, prompt, candidates, constraints):
    if task not in LABELS:
        raise ValueError("Unsupported task.")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 50000:
        raise ValueError("Invalid request text.")
    if not isinstance(constraints, dict) or not isinstance(candidates, list):
        raise ValueError("Provide a constraints object and a candidate list.")
    budget = finite_number(constraints.get("budget_usd", 0.05), "budget_usd")
    output = constraints.get("output_tokens", 500)
    if isinstance(output, bool) or not isinstance(output, int) or not 1 <= output <= 32000:
        raise ValueError("output_tokens must be an integer between 1 and 32000.")
    input_tokens = math.ceil(len(prompt) / 4) + 100
    ids = [m.get("id") for m in candidates]
    if any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("Candidate IDs must be unique non-empty strings.")
    allowed = constraints.get("allowed_models", ids)
    providers = constraints.get("allowed_providers")
    if not isinstance(allowed, list) or any(i not in ids for i in allowed):
        raise ValueError("allowed_models contains an unknown ID.")
    if providers is not None and (not isinstance(providers, list) or any(not isinstance(p, str) for p in providers)):
        raise ValueError("allowed_providers must be a list of provider IDs.")
    manual = constraints.get("manual_model")
    if manual is not None and manual not in ids:
        raise ValueError("Unknown manual model.")
    rows = []
    for model in candidates:
        inp = finite_number(model["input_usd_per_million"], "input rate")
        out = finite_number(model["output_usd_per_million"], "output rate")
        capacity = finite_number(model["context_tokens"], "context capacity")
        if not isinstance(model.get("provider"), str) or not isinstance(model.get("tasks"), list):
            raise ValueError("Candidate provider and supported tasks are required.")
        cost = (input_tokens * inp + output * out) / 1000000
        reasons = []
        if model["id"] not in allowed:
            reasons.append("model_not_allowed")
        if providers is not None and model["provider"] not in providers:
            reasons.append("provider_not_allowed")
        if task not in model["tasks"]:
            reasons.append("unsupported_task")
        if input_tokens + output > capacity:
            reasons.append("context_limit")
        if cost > budget:
            reasons.append("estimated_budget_exceeded")
        rows.append(dict(id=model["id"], provider=model["provider"], eligible=not reasons,
                         reasons=reasons, estimated_cost_usd=cost))
    eligible = [r["id"] for r in rows if r["eligible"]]
    manual_eligible = manual in eligible if manual is not None else None
    status = "eligible_candidates" if eligible else "no_match"
    if manual is not None and not manual_eligible:
        status = "manual_selection_blocked"
    return dict(status=status, eligible_models=eligible, manual_model=manual,
                manual_eligible=manual_eligible, candidates=rows, selected_model=None,
                estimated_input_tokens=input_tokens, reserved_output_tokens=output,
                budget_note="Approximate input tokens and reserved output; not a billing guarantee.",
                selection_note="Automatic model ranking is deferred until suitability evidence is available.")


def analyze(request, classifier=None, registry=None):
    if not isinstance(request, dict):
        raise ValueError("Request must be a JSON object.")
    prompt = request.get("prompt")
    classifier = classifier or Classifier()
    classification = classifier.predict(prompt)
    override = request.get("task_override")
    if override is not None and override not in LABELS:
        raise ValueError("task_override must be a supported task.")
    if classification.get("reason_code") in ("unsupported_request", "multiple_tasks"):
        return dict(version=VERSION, classification=classification, effective_task=None,
                    task_source="scope_guard", status="needs_clarification", constraints=None,
                    override_applied=False)
    task = override or classification["task"]
    result = dict(version=VERSION, classification=classification, effective_task=task,
                  task_source="explicit_override" if override else "classifier")
    if task is None:
        return dict(result, status="needs_clarification", constraints=None)
    registry = registry if registry is not None else json.loads((ROOT / "data/demo_registry.json").read_text())
    filtered = filter_candidates(task, prompt, registry["models"], request.get("constraints", {}))
    return dict(result, status=filtered["status"], profile_status=registry["status"], constraints=filtered)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("train")
    predict = sub.add_parser("classify")
    predict.add_argument("text")
    check = sub.add_parser("check")
    check.add_argument("request_file", type=Path)
    route = sub.add_parser("route")
    route.add_argument("request_file", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "train":
            model = train()
            result = dict(status="trained", examples=model["training_count"], algorithm=model["algorithm"])
        elif args.command == "classify":
            result = Classifier().predict(args.text)
        elif args.command == "route":
            from selector import route_request
            from profile_registry import parse_json
            result = route_request(parse_json(args.request_file.read_text(encoding="utf-8")))
        else:
            result = analyze(json.loads(args.request_file.read_text(encoding="utf-8")))
        print(json.dumps(result, indent=2))
        if args.command == "route" and result["status"] == "configuration_error":
            parser.exit(2)
    except (ValueError, KeyError, OSError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
