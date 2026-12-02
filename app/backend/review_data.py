"""Reproducible development-data audit, not the final course evaluation."""
from collections import Counter
import hashlib
import json
import re
from hybrid_router import ROOT, LABELS, Classifier, instruction
from scope_guard import SCOPE_VERSION, check_scope


def normalized(text):
    return " ".join(re.findall(r"[a-z0-9]+", instruction(text).lower()))


def audit():
    data = json.loads((ROOT / "data/training.json").read_text(encoding="utf-8"))
    probes_bytes = (ROOT / "data/development_probes.json").read_bytes()
    probes = json.loads(probes_bytes)["examples"]
    baseline = json.loads((ROOT / "data/development_baseline.json").read_text(encoding="utf-8"))
    rows = data["examples"]
    assert baseline["probe_sha256"] == hashlib.sha256(probes_bytes).hexdigest(), "Diagnostic set changed."
    assert len({r["id"] for r in rows}) == len(rows), "Duplicate training ID."
    signatures = [normalized(r["text"]) for r in rows]
    assert all(signatures), "Empty effective instruction."
    assert len(set(signatures)) == len(signatures), "Duplicate effective instruction."
    assert set(r["label"] for r in rows) == set(LABELS), "Unexpected labels."
    assert not set(signatures).intersection(normalized(r["text"]) for r in probes), "Exact diagnostic leakage."
    assert all(r.get("review_status") == "assistant_reviewed_team_review_pending" for r in rows)
    counts = dict(Counter(r["label"] for r in rows))
    assert len(set(counts.values())) == 1, "Unbalanced categories."
    before = {r["id"]: r["prediction"] for r in baseline["results"]}
    classifier = Classifier()
    def outcome(prediction):
        return prediction["task"] or "needs_clarification"
    results = []
    for probe in probes:
        prediction = classifier.predict(probe["text"])
        results.append(dict(probe, before=outcome(before[probe["id"]]), after=outcome(prediction),
                            after_scores=prediction["scores"], after_reason_code=prediction.get("reason_code")))
    def metrics(key):
        supported = [r for r in results if r["expected"] in LABELS]
        challenges = [r for r in results if r["expected"] == "needs_clarification"]
        return dict(supported_correct=sum(r[key] == r["expected"] for r in supported),
                    supported_total=len(supported),
                    supported_wrong=sum(r[key] != r["expected"] and r[key] != "needs_clarification" for r in supported),
                    supported_abstained=sum(r[key] == "needs_clarification" for r in supported),
                    challenge_abstained=sum(r[key] == "needs_clarification" for r in challenges),
                    challenge_total=len(challenges))
    report = dict(purpose="Visible development diagnostics, not held-out evaluation or generalization evidence.",
                  scope_version=SCOPE_VERSION,
                  scope_sha256=hashlib.sha256((ROOT / "scope_guard.py").read_bytes()).hexdigest(),
                  training_scope_flags=[r["id"] for r in rows if check_scope(r["text"])],
                  training_count=len(rows), counts=counts,
                  training_sha256=hashlib.sha256((ROOT / "data/training.json").read_bytes()).hexdigest(),
                  probe_sha256=hashlib.sha256(probes_bytes).hexdigest(),
                  model_sha256=hashlib.sha256((ROOT / "model.json").read_bytes()).hexdigest(),
                  before=metrics("before"), after=metrics("after"),
                  results=results,
                  limitations=["No exact overlap does not establish semantic independence.",
                               "All probes are developer-visible and must be excluded from final evaluation.",
                               "Class balance does not establish real-world representativeness.",
                               "Rule-based scope checks are incomplete; four-class scores remain uncalibrated."])
    (ROOT / "data/development_review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=2))
    print("Remaining mismatches:")
    for r in results:
        if r["after"] != r["expected"]:
            print(r["id"], repr(r["text"]), "=>", r["after"])
    return report


if __name__ == "__main__":
    audit()
