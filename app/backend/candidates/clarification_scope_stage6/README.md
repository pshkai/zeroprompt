# Step 3.6 — referential supporting relations

Implemented isolated `scope-extractor-0.5`, fixing the two remaining observed relation mismatches from extractor 0.4. The original UI/router, all historical versions, annotations and results remain unchanged. No integration or training occurred.

## Fixed cases

1. Draft the email and send it through my account. The two operations now have a same_artifact_support relation because it refers back to the drafted email. Both operation objects and their evidence remain intact. Sending remains an unsupported external action, so the result remains clarify / external_action; a supporting relation never grants execution capability.
2. Compare plan Red at 20 per month with plan Blue at 25 per month; recommend one. The recommendation now supports the comparison of those options. Both reasoning operations remain present and the scope result remains proceed.

## Rule boundaries

The added rule requires adjacent chosen, non-negated requested operations, a recognized connecting boundary, and an explicit bounded reference. Draft/send requires one stated email/message/letter/notice artifact followed by send it, send the draft or a matching that-artifact reference. Compare/recommend requires a comparison with an option-set cue followed by recommend one, one of them or another bounded reference to the compared choices. Matching task labels alone are insufficient.

Different named artifacts, recommendations for a new subject, explicit separate/independent instructions, intervening instructions, reversed order, deferred or negated operations and source-only content are excluded by the tested rule paths. The existing live-question/website-method rule and code-support rule remain unchanged. `relation_evidence` records antecedent/dependent spans and the matching basis. No task-classifier or selector behavior is added to this module.

## Verification

41 test methods pass: all prior tests plus six referential-relation methods with positive and negative variants. One bound regression run used the unchanged 52-case development annotations (seed revision 3).

| Metric | Extractor 0.4 | Extractor 0.5 |
| --- | ---: | ---: |
| Exact relation graphs | 50/52 | 52/52 |
| Correct scope action/reason | 52/52 | 52/52 |
| Exact requested-operation signatures | 52/52 | 52/52 |
| Data-origin field matches | 48/52 | 48/52 |
| Context field matches | 50/52 | 50/52 |
| Commitment field matches | 52/52 | 52/52 |

Only scope-seed-026 and scope-seed-027 changed relation graphs. Every operation object and every scope decision matches the saved previous version exactly after JSON decoding. There were no execution errors. `comparison.json` records this check; `development-check-run1` contains all raw outputs and metrics. The harness refuses to overwrite the saved run.

These are targeted tests and regression on observed development data, not independent validation or evidence of universal relation understanding. The rules were written with knowledge of these failures. A perfect relation score on this batch does not establish complete-frame accuracy: four data-origin and two context mismatches remain. Evidence-span quality, unfamiliar pronouns, multiple possible antecedents, nested operations, global independence cues and complex negation require broader assessment. References outside the bounded patterns can be missed, and the existing independent fallback is not a calibrated semantic conclusion.

## Run locally

```powershell
python -m unittest discover -s backend/candidates/clarification_scope_stage6 -p 'test_*.py' -v
python backend/candidates/clarification_scope_stage6/analyze.py --text "Draft the email and send it through my account."
python backend/candidates/clarification_scope_stage6/analyze.py --text "Compare plan Red with plan Blue; recommend one."
```

Everything uses local Python standard library. No provider requests, payments, dependency installation, live account actions or network lookup occurred. No learned model training, classifier threshold tuning, selector changes, UI edits, integration or frozen v3 evaluation occurred. `preservation.json` verifies all pre-existing project files except version-control internals and generated caches; `run-binding.json` hashes the inputs; `manifest.json` hashes this package. Existing uncommitted work is preserved.

The two targeted relation gaps are complete on the observed cases. Next steps should explicitly address the remaining context/data-origin limitations or undertake fresh reviewed development validation before any integration. Do not treat this batch as untouched evaluation evidence.
