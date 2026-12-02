# Step 3.6 — automatic scope extraction and expanded annotations

Implemented an isolated deterministic raw-request extractor, version `scope-extractor-0.1`, and expanded the editorial annotation seed from 28 to 52 examples. No learned detector, training, tuning or integration is included. This is an experimental module; it does not replace candidate 0.4 or the working router.

## Components

- `extractor.py`: segments explicit source/quoted content under bounded governing instructions, identifies operation/artifact cues, capability, commitment and negation, links alternatives and supporting/independent operations, and preserves original evidence offsets. Unknown instruction fragments normally yield an incomplete frame and unresolved decision; known coverage gaps are recorded below.
- `analyze.py`: standalone raw text -> automatic frame -> copied policy inspection. It never loads annotations during extraction, never calls the original router and never selects a model.
- `scope_contract.py` and `policy.py`: byte-identical copies from the prior isolated scaffold; no original module was changed.
- `annotations.json`: all 28 original rows unchanged, plus 24 examples with reviewed instruction/content spans, operation evidence, relations, context, capability, data origin, expected reasons and question targets.
- `annotation-review.json`: disclosed single editorial review and overlap/grouping record. The 24 new prompts have no normalized exact duplicates in scanned earlier JSON prompt fields. This does not establish semantic independence; known task families intentionally recur.
- `test_stage2.py`: 12 passing implementation and preservation test methods.
- `check_development.py`: one-run development diagnostic separating automatic extraction outcomes from policy outcomes on manually annotated facts. `run-binding.json` locks the implementation and annotations used. No routing-model training or comparison occurs.

## Recorded result and limitation

Read [the development report](development-check-run1/REPORT.md). Automatic actions/reasons match 47/52 expectations; the policy with editorial facts matches 52/52. Exact requested-operation signatures match only 37/52. Four supported requests remain unresolved and one mixed-output challenge incorrectly proceeds because an unrecognized first deliverable is dropped during header handling. The completeness flag is therefore not yet a reliable guarantee of full instruction coverage. Do not integrate this module based on these numbers.

The extractor remains a bounded, hand-authored compositional parser. It uses local operation, artifact and relation cues rather than a list of whole-sentence exceptions, but it does not provide general semantic understanding. Unfamiliar modifiers, preambles, discourse, nested quotes, negation scope and indirect instructions may fail. A decision can be correct while its extracted facts are incomplete. No confidence score or calibrated probability is claimed. Question templates come from the existing policy; they are not independently evaluated as natural-language dialogue quality.

## Local inspection

From the repository root:

```powershell
python backend/candidates/clarification_scope_stage2/analyze.py --text "Write a poem and implement a Python function."
python -m unittest discover -s backend/candidates/clarification_scope_stage2 -p test_stage2.py -v
```

The saved corpus run was invoked with `python backend/candidates/clarification_scope_stage2/check_development.py`. It refuses to overwrite `development-check-run1`; inspect its raw responses and summary instead of rerunning. No package installation, downloads, accounts, network access or payment are required.

## Annotation and preservation status

All 52 cases are observed development-only data. No training/development split has been assigned. Contrast variants retain the original family/paraphrase groups so related examples cannot be split accidentally. Later corpus merging must reconcile those groups with historical development templates. Single editorial review is disclosed; no independent human agreement is claimed. Existing frozen labels, historical results and diagnostic ledgers were not relabeled or used for inference in this stage.

`preservation.json` records the 216 pre-existing files (excluding version-control internals and generated Python caches). They were verified unchanged, including the UI, classifier, thresholds, selector, frozen v3, prior candidates and earlier stages. Existing uncommitted changes remain untouched. `manifest.json` hashes this new package. The initial quotation-boundary bug was fixed during unit-test development before the first bound diagnostic; there was no post-diagnostic score-driven change.

Next: review the recorded extraction completeness failures and annotation coverage before any further experimental changes. A learned scope detector, model/threshold selection, fresh validation and integration remain separate later stages.
