# Automatic scope extraction: first development diagnostic

This is an observed-development implementation check, not fresh validation or a new held-out score. The 52 English requests comprise the unchanged 28-case editorial seed and 24 new editorial examples, grouped into the same 14 semantic contrast families. Expected labels and manually supplied facts were authored before extractor execution. The implementation was designed with this development context, and neither the examples nor the author are independent of the design.

## Results

| Measure | Result |
| --- | ---: |
| Correct automatic action | 47/52 |
| Correct automatic reason | 47/52 |
| Policy correct with editorial frames | 52/52 |
| Exact requested-operation signature | 37/52 |
| Correct data-origin field | 48/52 |
| Correct context field | 47/52 |
| Correct commitment field | 48/52 |
| Supported requests proceeding correctly | 21/25 |
| Supported requests unresolved | 4/25 |
| Supported requests incorrectly clarified | 0/25 |
| Challenges correctly clarified | 26/27 |
| Challenges incorrectly proceeding | 1/27 |
| Execution errors | 0 |

Operation signature compares the multiset of task, capability, commitment and negation for requested operations. It excludes content-only actions. It does not score span boundaries, artifact identity or relation correctness, so 37/52 is not complete-frame accuracy. Field scores are also separate, not a joint-frame accuracy measure. Scope task labels are experimental cues, not predictions from the original learned classifier. No final model-selection or original-router outcomes were computed.

## Recorded failures (no post-result changes)

- scope-seed-007: an undecided title followed by an explicit compose instruction remains unresolved. The parser does not recover the operation after that preamble.
- scope-seed-017: fronted supplied-data context before the report instruction remains unresolved.
- scope-seed-023: two nominal poems with descriptive modifiers remain unresolved.
- scope-seed-024: a poem plus a Python checker incorrectly proceeds. The metadata/header handling drops the unrecognized first artifact while recognizing the second. This is a substantive false negative, including an overly optimistic completeness flag, not merely a harmless abstention.
- scope-expand-023: an instruction to reuse a tone before a rewrite operation remains unresolved.

There are additional frame mismatches even when the final decision is correct. Examples include omitted alternative operations, incomplete data-origin inference and missing-parameter context differences. The gap between 47 correct reasons and 37 exact operation signatures must not be hidden by reporting only the decision score.

The current bottleneck is raw extraction: the unchanged copied policy matches all editorial frames. This does not establish that the policy is universally correct, because the examples were authored under the same scope contract. No semantic accuracy claim follows from the unit tests.

## Boundaries and next decision

Twelve implementation test methods pass. During initial implementation a quotation-delimiter/header parsing defect was corrected against a contract test before binding the corpus run. That was a code correctness fix, not classifier training or score-driven corpus tuning. The bound corpus diagnostic ran once. No parameters, rules, labels or copied policy were changed after its results; the runner refuses to overwrite the saved run.

No training, feature fitting, threshold calibration, model selection, integration, provider calls or frozen v3 evaluation occurred. Original UI/runtime and all 216 pre-existing files were verified byte-identical. The raw-text module is isolated and uses only the Python standard library.

Next engineering review should address coverage/completeness of instruction segments before considering training or integration, especially headers that can conceal an unparsed deliverable. Better clause segmentation, evidence for every actual operation and explicit relation coverage need review. The current artifacts remain an experimental baseline. Any future adjustments using these examples are development work; a fresh reviewed validation set is still required after selecting a candidate. This run does not satisfy the separate 96-case validation protocol or justify promotion.
