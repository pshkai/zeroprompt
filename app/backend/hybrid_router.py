"""Local TF-IDF/softmax classifier and hard constraints. Standard library only."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata
from scope_guard import check_scope, clauses, explicit_task

ROOT = Path(__file__).resolve().parent
LABELS = ["writing", "summarization", "reasoning", "coding"]
VERSION = "hybrid-0.1"


def instruction(text):
    # Optional explicit boundary for data to summarize; not a security boundary.
    text = unicodedata.normalize('NFKC', text).replace('\u2019', "'")
    text = re.split(r"\bSOURCE\s*:", text, maxsplit=1, flags=re.I)[0].strip()
    # Output-format clauses and supplied source bodies should not overwhelm the
    # requested operation. These boundaries are heuristics, not a security filter.
    text = re.split(r"\b(?:return only|respond only|use fewer than|keep it under)\b", text, maxsplit=1, flags=re.I)[0]
    if re.search(r"\b(?:summari[sz]e|condense|recap|synopsis|compress)\b", text, re.I):
        text = text.split(':', 1)[0]
    return text.strip()


def features(text):
    head=instruction(text)
    words = re.findall(r"[a-z]+(?:'[a-z]+)?|\d+", head.lower())
    hints={explicit_task(c) for c in clauses(head)}-{None}
    # An engineered operation cue is a learned feature, not a forced label.
    cue=['operation:'+next(iter(hints))]*3 if len(hints)==1 else []
    return words + [a + " " + b for a, b in zip(words, words[1:])] + ['lead:'+w for w in words[:8]] + cue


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


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('text')
    print(json.dumps(Classifier().predict(parser.parse_args().text),indent=2))
