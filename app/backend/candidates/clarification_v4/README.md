# Clarification candidate 0.4

Opt-in successor to candidate 0.3. This candidate version is separate from the frozen v3 evaluation release. The current UI, original runtime, classifier, thresholds, selector, previous candidates and frozen evaluation inputs/results remain unchanged. No held-out evaluation was rerun and no integration occurred.

## Changes

- Provided-data lookup: finding a value in supplied, provided or pasted data can proceed without being mistaken for live access. Explicit external fetching and later external lookup clauses still trigger clarification. Other unsupported actions retain their checks.
- Deferred operation choices: recognize requests that explicitly defer choosing between operations, including waiting until the user chooses or asking which operation to perform. Uncertain parameters with a clear operation continue to proceed.
- Missing references: recognize bounded formulations referring to earlier agreements, suggestions, methods or an unspecified previous task. Explicit operations with reference words as their topic are tested as counterexamples.
- Multiple deliverables: recognize additional output-list wrappers, numbered task introductions and nominal deliverables, while retaining same-artifact code exceptions.

The adapter is unchanged from candidate 0.3. Only the candidate scope guard and its tests were extended. The classifier receives the original request text.

## Verification

Fourteen test methods pass, covering the original 20 development pairs (40 sides), legacy scope checks, new positive and negative cases, classifier/model identity, dependency isolation and preservation hashes for the original runtime, UI and frozen evidence. Earlier candidate and validation package manifests were also verified.

Regression on the already-observed 64-case development batch:

| Measure | Candidate 0.3 | Candidate 0.4 |
| --- | ---: | ---: |
| Correct guard action | 48/64 | 64/64 |
| Supported requests incorrectly blocked | 1/32 | 0/32 |
| Challenge requests caught by guard | 17/32 | 32/32 |
| Correct final outcomes | 52/64 | 57/64 |

Five final outcomes were fixed: dv-009, dv-035, dv-038, dv-054 and dv-056. No final-outcome regressions occurred in this batch. Some improved guard detections do not add a correct final outcome because the original classifier already requested clarification.

Seven final errors remain downstream of the guard: dv-001, dv-002, dv-003, dv-008, dv-022 and dv-028 still produce classifier uncertainty; dv-031 receives writing instead of coding. The classifier was not tuned to these cases.

## Limitations and next step

These are post-tuning regression results on observed cases used to motivate the fixes, not independent validation, held-out accuracy or evidence of universal semantic understanding. The original paired examples are also observed development data. Bounded rules can still fail on unfamiliar wording, quotations, negation and complex combinations. Passing this batch alone does not justify integration. Next, validate on a fresh, separately reviewed development batch before making an integration decision. Any future held-out performance claim requires fresh reviewed final evaluation data.

## Run locally

From the repository root:

```powershell
python -m unittest discover -s backend/candidates/clarification_v4 -p test_candidate.py -v
python backend/candidates/clarification_v4/router.py backend/candidates/clarification_v4/request.example.json
```

Python standard library only; no paid services or provider calls. The current interface continues to use the original runtime. The adapter retains the existing task-override restriction.

`regression-results.json` records all 64 candidate responses and comparison outcomes. `manifest.json` records package hashes and the predecessor manifest hash. `development-pairs.json` preserves the original paired cases; it is not a new validation set.
