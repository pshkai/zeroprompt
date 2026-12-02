# Step 3.6 — isolated implementation and annotation seed

Status: structured-frame scaffold and initial reviewed annotation seed complete. No training, tuning, calibration, router integration or held-out evaluation occurred. This is not a new automatic clarification candidate and is not a replacement for candidate 0.4.

## Implemented

- `scope_contract.py`: validates structured facts, operation IDs, relations and exact character-span evidence against the original text.
- `policy.py`: deterministic scope policy over supplied semantic frames, returning proceed, clarify or unresolved with reasons and question templates. It distinguishes deferred choices, missing operations, actual unsupported execution, independent cross-family outputs and supporting operations. It does not assign models or import the existing router.
- `analyze.py`: local inspection CLI for supplied frames. Raw text gets a preliminary explicit SOURCE boundary and an incomplete frame; it always remains unresolved. Quotation and discourse understanding are not implemented. An automatic semantic extractor and any learned detector are later work.
- `annotations.json`: 28 newly authored development examples in 14 contrast groups, with instruction/content spans, operation evidence, roles, commitment, capabilities, relations, data origin, context dependency, expected action/reason/task, question target and editorial rationale.
- `test_stage1.py`: nine passing contract/preservation test methods, including supplied-frame policy cases, malformed inputs, uncertain facts, relation conflicts and nonmutation.

## What the checks establish

The policy conforms to the supplied, manually authored semantic frames. Frames include facts that a future extractor would have to infer. Expected labels are outside the input frame; the policy does not read them. Nevertheless, perfect agreement on these examples is NOT measured natural-language accuracy, generalization, validation of a learned detector, or evidence that the prior failures are fixed. No predictions were requested on the previous 64-case batch or frozen v3 inputs.

The 28 annotations are an initial seed, not a sufficient training corpus or a final evaluation set. They cover draft/send, supplied/live data, choosing an answer/operation, parameter/operation uncertainty, code/supporting tests, absent operation/content, quoted/executed actions, negation, mixed data access, media/text, vague operations, nominal output lists, deferred external actions and prior references. Missing source content is annotated as a missing execution parameter when the operation is clear. Two independent outputs in the same task category remain a single routable category under the existing task policy.

Review is disclosed single editorial review by the author/editor. No independent human reviewer, agreement score or blind labeling is claimed. All cases are development-only and grouped, with no train/development split assigned. Paired contrasts must stay together; when merged with older data, related historical templates must also be grouped. The lexical audit checks normalized duplicates in available prior JSON prompt fields only; it does not prove semantic separation. The historical diagnostic ledger remains unchanged and has not been silently converted into semantic annotations.

## Local commands

From the repository root:

```powershell
python -m unittest discover -s backend/candidates/clarification_scope_stage1 -p test_stage1.py -v
python backend/candidates/clarification_scope_stage1/analyze.py --frame backend/candidates/clarification_scope_stage1/example-frame.json
python backend/candidates/clarification_scope_stage1/analyze.py --text "Summarize this. SOURCE: A train arrived."
```

The frame example demonstrates multiple-output clarification using human-supplied facts. The raw-text example returns unresolved. Both are standalone inspections, not API integrations. No dependency installation, network calls, account or paid service is required.

## Boundaries and next work

The original UI, classifier, thresholds, selector, frozen v3, prior candidates, validation evidence and design package are unchanged. `preservation.json` hashes all 206 pre-existing project files except version-control internals and generated Python caches. Checks verify those bytes, not a clean Git working tree; earlier uncommitted changes remain untouched. `manifest.json` hashes this new package.

Before training: expand and review semantic annotations beyond this seed, reconcile family groups across old/new development data, assign a grouped training/development split and implement a raw-text extractor with an explicit unresolved output. Review conflicting frame facts rather than assuming structural validation guarantees correct meaning. Keep extractor experiments and any learned scope model isolated. Training and model/threshold selection remain a subsequent stage; no configuration was selected by measuring router outcomes here. Fresh validation is authored and locked only after a candidate is selected. Integration remains a separate decision.
