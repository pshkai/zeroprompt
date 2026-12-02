# Clarification candidate 0.2

Implemented as an opt-in local candidate after inspecting frozen v3 results. The existing UI and default server continue to use the preserved v3 runtime. No frontend changes, retraining, threshold changes or selector changes were made. No held-out evaluation was rerun.

## Changes

- Clarify explicitly unresolved alternatives before interpreting the mentioned operations as separate tasks.
- Clarify selected missing references to a prior conversation and bounded vague requests.
- Recognize distinct operations across sentences, semicolons, separate-task wording and labeled deliverables.
- Detect additional live lookup, account-change and media-transformation requests.
- Keep paired text/code requests, related code explanations/tests, same-task substeps, negated actions and SOURCE data from triggering the added checks in the covered development cases.

Each clarification records a candidate scope version, reason code, rule identifier, matched clause and an actionable message. This is still a bounded pattern system, not a semantic parser or security boundary. Quotations outside SOURCE, complex negation, pronouns, implicit tasks and unusual formulations may be misunderstood. A guard pass means continue to the classifier; it does not guarantee correct classification.

## How it preserves the original implementation

scope.py owns candidate rules. CandidateClassifier reuses the exact original Classifier.predict code object and model file, rebinding only check_scope in a private function-globals dictionary. It does not monkey-patch the original module. Thus the vectorizer, model weights, thresholds and prediction arithmetic remain unchanged. The original selector receives this candidate classifier through its existing dependency argument.

The candidate CLI uses the same v2 illustrative catalog and unchanged selector. For this candidate interface, task_override is rejected so unresolved-intent clarification cannot be bypassed. The original API override behavior is unchanged. This candidate has not been connected to the UI or published; changing which backend the UI uses is a separate integration step.

## Run locally

From the repository root:

```powershell
python -m unittest discover -s backend/candidates/clarification_v2 -p test_candidate.py -v
python backend/candidates/clarification_v2/router.py backend/candidates/clarification_v2/request.example.json
```

The example returns clarification before profile selection. To try another request, use a separate JSON file with a prompt and optional existing priority/constraints fields. No provider calls or third-party packages are used.

## Development evidence

20 paired cases (40 sides) cover desired clarification and nearby requests that should proceed. All 40 guard expectations pass after development iteration; all seven candidate test methods pass, including seven reused legacy scope test methods. The tests confirm identical classifier code/model values, isolation of the original scope dependency, early stopping before selection, and checksums of protected v3 runtime/UI/snapshots and saved results.

The paired data intentionally informed these rules and was authored with knowledge of v3 failures. It is development evidence, not a new independent benchmark. development-results.json includes original/candidate guard reason codes for transparency; exact reason-code matching is not an end-to-end task-accuracy metric. Do not present 40/40 as held-out accuracy or compare it directly with the original 120-case evaluation score.

Next: review a broader separate development-validation set for missed wording and false positives before considering integration. Keep candidate classifier/threshold/selector tuning outside this increment. Any future evaluation claim needs an untouched reviewed set; the frozen v3 results remain the original evidence.
