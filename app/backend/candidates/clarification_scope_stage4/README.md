# Step 3.6 — operation-fact extraction review and revision

Implemented isolated `scope-extractor-0.3`. Reviewed all ten operation-signature mismatches from extractor 0.2. Nine were omitted operations and are fixed on the observed development set. One is retained as a documented representation-granularity discrepancy. The existing 52 annotations, policy, classifier and historical results are unchanged.

## Changes

- Extract the first alternative after a choice preamble instead of dropping it with the preamble. Recover modified nominal alternatives on both sides of or/and when explicit operation deferral is already established.
- Preserve each alternative's evidence, task/capability and deferred commitment. An external capability mentioned as an unchosen alternative is not treated as requested execution.
- Retain an explicitly requested prior operation as an operation with unknown task/capability and chosen commitment. Do not invent the absent prior instruction.
- Retain a vague operation with unknown task/capability and uncertain commitment, while leaving its surrounding context out of the operation list.
- Keep an unknown nominal alternative visible with unknown facts. Do not guess its task to make a frame appear complete.
- Keep commitment statements such as The operation is undecided as scope context rather than an extra alternative.

The additional `known_operation_facts` field describes whether the extracted operations have known capability and, when applicable, text/code task facts. An external operation does not require a supported task label. This field does not claim that all instructions were extracted or that all relations, context and source facts are correct. Clarification can be well-founded even when the requested prior operation remains unknown.

## Results and evidence

29 test methods pass, including prior completeness tests and eight operation-fact methods. Tests cover first and later alternatives, unknown alternatives, prior-reference placeholders, vague operations, deferred external actions, context statements, answer-option counterexamples and source text isolation.

| Observed 52-case development metric | Extractor 0.2 | Extractor 0.3, final run |
| --- | ---: | ---: |
| Correct action | 52/52 | 52/52 |
| Correct reason | 52/52 | 52/52 |
| Exact requested-operation signature | 42/52 | 51/52 |
| Correct data origin | 48/52 | 48/52 |
| Correct context | 50/52 | 50/52 |
| Correct commitment | 52/52 | 52/52 |
| Execution errors | 0 | 0 |

All nine omitted-operation cases improved, with no final action or operation-signature regressions versus 0.2. Signature equality compares requested-operation task, capability, commitment and negation multisets. It does not test all relations, artifact identity or exact span equivalence, and must not be called complete semantic-frame accuracy. Data-origin/context errors also remain outside this focused change.

Two runs are preserved. The first recovered all nine omissions but introduced a false extra operation for the commitment statement The operation is undecided, yielding 50/52 exact signatures. A focused clause-role fix and regression test removed it. The second run yields 51/52. The first run's bound implementation is preserved under `development-check-run1/inputs`; `run-binding.json` binds the final implementation. This is iterative, observed-development rule refinement, not fresh validation or a trained model. The harness refuses to overwrite either saved run.

## Retained annotation discrepancy

`scope-expand-004`: What is the water level right now? Check the river authority website.

The historical annotation has one requested operation, the website instruction. The extractor retains two grounded clauses: the live question and the website lookup instruction. Removing the first clause purely to match the one-operation count would discard valid request evidence. The action/reason is correctly external_live_lookup in both versions.

The editorial review therefore records this as a representation-granularity discrepancy, not another dropped operation. A future annotation policy needs to specify whether a question plus its retrieval method is represented as one grouped operation with multiple spans, or as two linked clauses. The current extractor's default independent relation does not establish that these are semantically independent tasks. No historical label is changed, and no adjusted 52/52 signature score is claimed. See `fact-review.json` for the per-case review and `comparison.json` for the fixed/remaining IDs.

## Limitations and next step

This remains a bounded, English, rule-based experiment. The patterns are informed by known development examples; the results do not demonstrate generalization. Choice preambles, implicit references, negation scope and unfamiliar wording can still fail. Unknown placeholders preserve evidence rather than solve the missing meaning. The known-operation flag and frame completeness flag are not guarantees of semantic correctness.

Next, settle the question/method annotation convention before expanding signature-based evaluation, and validate a selected candidate on genuinely separate reviewed development cases. Do not treat this regression set as untouched data or integrate on these scores. Remaining data-origin/context and relation errors should be reported separately from operation-signature matching.

## Run locally

```powershell
python -m unittest discover -s backend/candidates/clarification_scope_stage4 -p 'test_*.py' -v
python backend/candidates/clarification_scope_stage4/analyze.py --text "Before starting, ask me to choose between a travel slogan and a fare calculation."
python backend/candidates/clarification_scope_stage4/analyze.py --text "Please repeat the task from yesterday; that conversation is unavailable here."
```

All work uses local Python standard library with no provider calls, payments, downloads or new dependencies. Nothing is wired into the working UI or router. No learned model was trained, no classifier thresholds or selector were changed, and no frozen v3 evaluation was rerun. `preservation.json` and checks verify all pre-existing project files except generated caches and version-control internals. `manifest.json` hashes this package. Previous candidates, design artifacts, annotations, validation evidence and existing uncommitted work remain unchanged.
