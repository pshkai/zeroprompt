# Clarification candidate 0.3 — targeted false-positive fixes

Opt-in successor to candidate 0.2. This name is separate from the frozen v3 evaluation release. The previous candidate, its 64-case validation, the frozen v3 inputs/results, current UI and original runtime remain unchanged. No integration, classifier change, threshold change, selector change or held-out rerun occurred.

## What changed

External-action checks now examine the requested object's position after the action verb. A meeting/account/order mentioned later as the topic no longer suffices. Examples: “Update the wording of this meeting invitation” and “Change the order of these sentences” proceed; “Update my account's phone number” and “Cancel my booking” still clarify. Explicit account/contact targets include reservations, membership and address/number changes. A separate external operation later in the request still triggers clarification.

A narrow parameter-preamble rule recognizes an undecided title, filename, character name or option name followed by an explicit operation. It removes that preamble only for the scope check, then analyzes the remaining instructions normally. It does not remove text from the learned classifier's input. An actual unresolved choice of operations still clarifies. An undecided filename followed by code plus an unrelated external action still clarifies; it is not a blanket bypass.

No general semantic understanding is claimed. These remain bounded patterns. Other objects, quotations, complex negation and indirect requests may still be missed or blocked. The inherited provided-data/live-lookup false positive is outside these two targeted fixes and remains documented below.

## Checks and results

Ten test methods passed, including the original 20 paired development cases (40 sides), seven reused legacy scope methods, new topic/object and parameter/intent counterexamples, model/code identity checks, scope-dependency isolation and preservation hashes. Tests include real external actions, genuinely unchosen operations and later independent tasks so the exceptions cannot simply suppress all clarification.

A regression pass on the already-observed 64-case development batch produced:

| Measure | Candidate 0.2 | Candidate 0.3 |
| --- | ---: | ---: |
| Correct guard action | 41/64 | 48/64 |
| Supported requests incorrectly blocked | 7/32 | 1/32 |
| Challenge requests caught by guard | 16/32 | 17/32 |
| Correct final outcomes | 48/64 | 52/64 |

All six newly introduced supported false blocks were removed: dv-001, dv-002, dv-007, dv-015, dv-020 and dv-030. Four final outcomes were restored, with no new final-outcome regressions on this batch. The other two requests already failed downstream classification in the earlier run, so a corrected guard alone did not fix their final outcome. Explicit reservation targeting also catches dv-060 at the guard stage; it had already been clarified by the learned classifier, so this adds no final correct outcome.

The remaining supported guard block is dv-009: finding a recorded temperature in supplied data. The inherited live-lookup rule still overrides that context. Many ambiguity and multiple-task formulations remain missed. Challenge guard recall is only 17/32 (53.1%), so the earlier 75% promotion threshold is still not met. This is not a recommendation to integrate the candidate.

These are post-tuning regression results on data used to motivate the fixes, not fresh validation or a new held-out accuracy claim. The earlier validation report is preserved as original evidence. A new untouched development-validation batch is needed before deciding whether to integrate, and a fresh reviewed final set for any new held-out claim.

## Run locally

From the repository root:

```powershell
python -m unittest discover -s backend/candidates/clarification_v3 -p test_candidate.py -v
python backend/candidates/clarification_v3/router.py backend/candidates/clarification_v3/request.example.json
```

The adapter remains opt-in and keeps the existing override restriction. The current interface continues using the original runtime. Python standard library only; no accounts, provider calls or paid services.

regression-results.json records all 64 new candidate outcomes and the prior candidate comparison. manifest.json hashes this candidate package. The copied development-pairs.json is the original observed development set, not new data.
