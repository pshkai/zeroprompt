# Candidate 0.4: fresh development validation

Completed 2026-11-29 (Asia/Bangkok). **Failed the predeclared development promotion screen. Keep the candidate opt-in; do not integrate on this evidence.** No tuning or integration was performed.

## Design

64 newly authored English requests were labeled and reviewed before inference: eight each writing, summarization, reasoning and coding; 16 ambiguous, eight multiple-task and eight unsupported. A disclosed single editorial review supplied the labels. The author knew the previous failures; this is separate development validation, not blinded external testing or a new final held-out score. Lexical auditing found no exact duplicates in scanned prompt-bearing training/development/evaluation JSON fields and Python test literals. Maximum token-set Jaccard was 0.4167. Familiar semantic families deliberately recur; new wording does not establish statistical independence.

Cases, review, audit, runner and fixed candidate were hash-bound before the run. Each request was scored once against the original runtime and candidate 0.4. No task override or UI changes were used. Scoring uses the direct local adapter with its existing defaults, not an HTTP/browser or generated-answer test. Exceptions count as failures. The original baseline here is the deployed router, not candidate 0.3.

## Results

| Measure | Original runtime | Candidate 0.4 |
| --- | ---: | ---: |
| Correct guard decisions | 36/64 (56.25%) | 37/64 (57.81%) |
| Challenge requests caught by guard | 4/32 (12.50%) | 5/32 (15.63%) |
| Supported requests blocked by guard | 0/32 | 0/32 |
| Correct final supported routes | 26/32 (81.25%) | 26/32 (81.25%) |
| Correct final challenge clarification | 24/32 (75.00%) | 25/32 (78.13%) |
| Correct final outcomes | 50/64 (78.13%) | 51/64 (79.69%) |
| Execution errors | 0 | 0 |

The predeclared screen required challenge guard recall of at least 75%, zero newly blocked supported requests, no reduction in final correctness versus the original runtime, and no execution errors. Only recall failed: 5/32 is below the required 24/32. A small overall improvement does not compensate for this failure.

## What failed

The candidate guard caught none of the 16 ambiguous requests, one of eight multiple-task requests and four of eight unsupported requests. Of the 27 challenges missed by the guard, 20 still received clarification from the unchanged classifier. Thus final clarification totals conceal weak explicit scope detection; a clarification caused by classifier uncertainty does not demonstrate recognition of the intended ambiguity.

- Deferred choices: fresh04-033 (hold off until choosing a recap or rewrite) and fresh04-040 (ask which operation before extracting points or building a parser) were incorrectly routed. Other ambiguity requests were missed by the guard but often stopped by classifier uncertainty.
- Independent tasks: fresh04-050, fresh04-052, fresh04-054 and fresh04-056 were incorrectly routed as one task. Connectors and nominal deliverables beyond the bounded rules remain gaps.
- Unsupported live retrieval: fresh04-061, requesting a live station departure board from its website, was incorrectly routed as summarization. Other guard misses include account upgrade, funds transfer and website inventory checks, though their final outcomes were clarification.
- Supported requests: fresh04-002, fresh04-009, fresh04-010, fresh04-012, fresh04-014 and fresh04-021 reached the classifier without a scope block but produced uncertainty. Four concern supplied-data extraction or condensation. There were no incorrect supported task-label selections; the six supported failures were unnecessary final clarification.

The sole final improvement over the original runtime was fresh04-051: debugging a sorting routine plus a separate birthday greeting now clarifies. There were no final-outcome regressions versus the original runtime on this batch.

## Interpretation and limits

The previous 64/64 guard result and 57/64 final result were post-tuning regression scores on a different, already-observed batch. The fresh scores show those results did not transfer to these wording variations; they cannot be compared as a controlled accuracy change because the datasets differ. The fresh batch is small, synthetic, deliberately challenging, balanced by design and reviewed by one editor. It does not estimate real-user traffic accuracy, provider answer quality, latency, cost savings or actual model suitability. The selector still uses illustrative profiles.

No candidate edits, classifier/threshold/selector changes, original UI edits, frozen v3 reruns or integration occurred. Hash verification passed before and after the run for the fixed candidate, original runtime/UI, frozen snapshot and v3 results, and earlier candidate/validation evidence. Python standard library only, with no provider calls or paid services.

Next decision: retain the candidate as an experiment and review broader intent/scope approaches before any further implementation. This batch is now observed development evidence. Any subsequent tuning against its failures requires another fresh reviewed validation batch for an unbiased post-change check.

## Evidence

- ../cases.json: fixed requests, labels and case-level rationales.
- ../LABEL-REVIEW.md and ../overlap-audit.json: pre-run editorial review and lexical audit.
- ../protocol.json: predeclared screen and input bindings.
- raw.jsonl: both systems' complete outcomes for all requests.
- summary.json: metrics and pre/post preservation bindings.
- ../manifest.json: completed package hashes.

The runner refuses to overwrite run1. Inspect saved evidence instead of rerunning it. Original invocation: `python backend/candidates/clarification_v4_validation/run_validation.py`.
