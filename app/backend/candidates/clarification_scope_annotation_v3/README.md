# Resolved operation-count annotation discrepancy

The convention is now explicit: **count two operation-bearing clauses, linked as supporting one requested answer**. The live question and its website-retrieval instruction both retain their evidence. This follows the same distinction already used for code plus supporting tests: operation entries are not necessarily independent deliverables.

Read [the counting convention](COUNTING-CONVENTION.md). `adjudication.json` preserves the full before/after case and editorial rationale. `annotations.json` is a new development annotation revision; it is not the frozen v3 evaluation. Only scope-expand-004 changes, and its expected clarification action/reason does not change. All 51 other rows are preserved.

## Verification using saved outputs

No extractor was rerun or changed. `audit_revision.py` checks corpus membership, exact changed-case scope, schema/evidence spans, unchanged requests and scope labels, the supporting relation and preservation hashes. It then compares the SAME saved extractor 0.3 outputs against both annotation versions.

| Saved-output metric | Historical annotations | Revised annotations |
| --- | ---: | ---: |
| Exact requested-operation signatures | 51/52 | 52/52 |
| Correct action/reason | 52/52 | 52/52 |

The signature increase comes solely from correcting the annotation's omitted clause. It is not improved extraction, a new experiment, fresh validation or proof of complete semantic understanding. The old score remains valid for its old labels and is not overwritten.

**Remaining relation error:** extractor 0.3 labels the two clauses independent. The adjudicated relation is same_artifact_support. That is now documented separately and has not been fixed in this annotation-only stage. Other previously recorded data-origin/context and relation limitations also remain. The next implementation task, if pursued, is relation extraction rather than changing operation count again.

`audit-results.json` stores the scores, source hashes and explicit relation mismatch. The audit refuses to overwrite its saved result. It can be inspected without invoking any model or router. The audit used only local Python standard library and schema validation.

All 289 pre-existing project files were verified unchanged, including original UI/runtime, classifier, thresholds, selector, frozen v3 inputs/results and all historical candidates, labels and outputs. No training, tuning, integration, provider call, paid service or new inference occurred. This review uses disclosed single editorial adjudication after observing results; no independent agreement is claimed.
