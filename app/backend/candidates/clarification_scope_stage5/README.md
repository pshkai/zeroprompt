# Step 3.6 — live question / retrieval-method relation fix

Implemented isolated `scope-extractor-0.4`. This is a targeted relation revision, not an integration or new trained model. It uses the adjudicated development annotation revision 3 unchanged; that annotation revision is unrelated to frozen v3 evaluation.

## Changed behavior

For What is the water level right now? Check the river authority website., the extractor retains both grounded operation clauses and links op1 -> op2 with `same_artifact_support`. The website instruction is a retrieval method supporting one requested answer. The action remains clarify / external_live_lookup because live access is unsupported. No website is actually accessed.

The bounded rule requires two chosen, non-negated requested live operations, a preceding What is question with a question-mark boundary, and an immediately following source-only Check ... website instruction. It excludes explicit independence markers and intervening instructions. A lexical subject connection or declared water-level -> river/water authority/monitoring alias must connect the question to the source. Merely sharing external_live capability is insufficient. `relation_evidence` records the rule, matching basis and original question/method spans.

Unrelated website subjects, instructions requesting an additional fact after the website name, another/different-source modifiers, negated/deferred actions, reversed order, intervening commands and source-text content do not receive this supporting link in the tested cases. Existing code-support and deferred-alternative rules remain in place. The policy, scope contract and original learned router are unchanged.

## Checks

35 test methods pass, including all earlier tests and six new relation methods with positive and negative variants. Tests verify both operation spans survive and no external capability is made available by the supporting relation.

One regression run on the 52 already-observed development requests produced:

| Metric, same revised annotations | Extractor 0.3 saved outputs | Extractor 0.4 |
| --- | ---: | ---: |
| Correct action/reason | 52/52 | 52/52 |
| Exact operation signatures | 52/52 | 52/52 |
| Exact relation graphs | 49/52 | 50/52 |

The only changed relation graph is scope-expand-004, the targeted case. Every extracted operation object and every scope decision is byte-equivalent after JSON decoding to the saved prior outputs. This comparison uses the same revised labels on both sides; it does not conflate the earlier annotation-only score increase with this code fix.

Two relation mismatches remain outside this fix: scope-seed-026 (draft an email and send it) and scope-seed-027 (compare plans and recommend one) still receive independent rather than annotated same-artifact-support links. Data-origin matches remain 48/52 and context matches 50/52. A correct action, operation signature or target relation does not establish complete semantic-frame accuracy.

## Limits

These are targeted tests and observed-development regression results, not fresh validation or a real-user accuracy claim. The source connection is a bounded linguistic heuristic, not a factual verification that a website has the requested answer. Shared subject words can be ambiguous, and implicit/unfamiliar retrieval methods can be missed. The water-source alias is an explicitly declared hand-authored cue informed by the diagnosed case. Unsupported or ambiguous relation structures remain subject to the existing fallback, which is not a calibrated claim of independence. No general relation-extraction completeness is claimed.

## Local inspection

```powershell
python -m unittest discover -s backend/candidates/clarification_scope_stage5 -p 'test_*.py' -v
python backend/candidates/clarification_scope_stage5/analyze.py --text "What is the water level right now? Check the river authority website."
```

`development-check-run1` contains the saved raw frames, decisions and relation metrics. The diagnostic runner refuses to overwrite it. `comparison.json` verifies the targeted-only change. `run-binding.json` records input hashes; `manifest.json` records package hashes.

Everything uses local Python standard library: no provider calls, downloads, paid services or live lookup. No training, classifier tuning, threshold/selector changes, UI edits, integration or frozen v3 rerun occurred. All pre-existing project files were verified unchanged, including old extractors, annotations, results and existing uncommitted work. The next decision should consider the remaining relation gaps and a fresh reviewed validation batch before any integration.
