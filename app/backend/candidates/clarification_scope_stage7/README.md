# Step 3.6 — context and data-origin fixes

Implemented isolated `scope-extractor-0.6` after reviewing the six remaining field mismatches in extractor 0.5. All six are treated as bounded extraction errors under the existing annotation convention; no annotation label or original prompt was changed. See `field-review.json` for individual findings.

## Changes

- Detect supplied inline comparison values (multiple for/at prices) and explicitly labeled fares/prices/rates/costs used by a chosen reasoning operation. Numbers alone, output-length constraints and hypothetical alternatives do not establish supplied data under this rule.
- Distinguish a quoted creative-output constraint from quoted transformation input. A scene containing the literal line Close my account remains unspecified provenance; summarizing or rewriting an actual quotation uses supplied input. Both remain protected from executing the quoted action under the existing region masking.
- Mark a clear rewrite of a referenced paragraph/invitation/letter/message without its content as missing_parameter. This records an execution prerequisite, not missing task intent, and does not force scope clarification.
- Recognize explicit SOURCE content, transformation quotations and local colon-delimited rewrite content as available input. A stated provided/supplied source reference records provenance without claiming its contents are present.
- Return `input_facts` evidence for origin and missing-input judgments. `source_content_present` indicates recognized present content/inline values, while stated-source references alone do not set it. Origin evidence preserves exact original spans. This flag is a bounded detector result, not proof that every required input exists.

Live operations remain accounted for independently: supplied facts plus a requested live lookup yield mixed provenance, and actual live access still triggers clarification. The new field extraction does not change operations, relations, policy, task classifier, thresholds or selector.

## Verification

48 test methods pass, including all prior checks and seven new input-fact methods. Counterexamples cover numeric output constraints, creative quotations versus source quotations, present versus absent rewrite text, mixed supplied/live requests and evidence offsets.

One bound regression run on the unchanged 52 observed development cases produced:

| Metric | Extractor 0.5 | Extractor 0.6 |
| --- | ---: | ---: |
| Data-origin matches | 48/52 | 52/52 |
| Context matches | 50/52 | 52/52 |
| Commitment matches | 52/52 | 52/52 |
| Correct scope action/reason | 52/52 | 52/52 |
| Exact operation signatures | 52/52 | 52/52 |
| Exact relation graphs | 52/52 | 52/52 |

Only the four reviewed data-origin fields and two reviewed context fields changed. All operation objects, relation graphs, commitment values and scope decisions match the saved predecessor exactly after JSON decoding. No execution errors occurred. `comparison.json` lists the affected IDs and checks. `development-check-run1` preserves the raw outputs and metric summary; the runner refuses to overwrite it.

## Interpretation and limitations

This is targeted rule refinement against already-observed development failures. Perfect matches on these scored fields are not fresh validation or complete semantic-frame accuracy. The metrics do not verify every evidence boundary, artifact meaning, natural-language explanation, hidden dependency or possible instruction. No real-world accuracy, calibrated confidence or promotion claim is made.

The price/fare recognizer is intentionally bounded and does not cover all forms of inline facts, units or word-number expressions. Source-region interpretation remains dependent on the existing parser. A global source block or quote does not prove correspondence to every operation in a complex request. Missing-source detection is scoped to recognized rewrite requests and is not a universal answer-readiness check. Present-source and supplied-provenance judgments can be ambiguous when quoted strings, source names or formatting instructions overlap. These limitations require separate validation rather than more claims from the same regression batch.

## Run locally

```powershell
python -m unittest discover -s backend/candidates/clarification_scope_stage7 -p 'test_*.py' -v
python backend/candidates/clarification_scope_stage7/analyze.py --text "Compare plan Red at 20 with plan Blue at 25; recommend one."
python backend/candidates/clarification_scope_stage7/analyze.py --text "Rewrite my paragraph in a formal tone."
```

The first example records supplied facts; the second records a missing execution parameter while preserving a routable writing operation. Neither invokes a provider or generates the requested answer.

Everything uses local Python standard library. No paid services, downloads, network calls, learned-model training, classifier tuning, integration, UI changes or frozen v3 evaluation occurred. `preservation.json` verifies all pre-existing project files apart from generated caches and version-control internals; prior extractors, labels, frozen evidence and uncommitted work remain untouched. `run-binding.json` records regression inputs and `manifest.json` hashes this package.

Next: lock a selected experimental version and perform genuinely separate, reviewed development validation before any integration decision. All 52 cases here remain observed development evidence permanently.
