# Step 3.6 — extraction completeness revision

Implemented isolated `scope-extractor-0.2` in this directory. The previous extractor, code, annotations and results remain unchanged. This is an authorized hand-authored rule revision using observed development failures, not a trained detector or fresh evaluation.

## Changes

- Parse an explicit output header separately from its body. A header can no longer cause a whole unrecognized first deliverable to be treated as metadata.
- Split explicit output lists independently of whether the next item is recognized. Preserve unknown fragments in the output, set incomplete and return unresolved instead of silently proceeding.
- Check declared output counts (two, three, four, numeric counts and both) against extracted operations. A mismatch forces unresolved; it does not invent an operation or task label.
- Recognize bounded noun-phrase heads such as lake poem and mountain sonnet while keeping their topic tails from changing the task category.
- Retain recognized parameter/context prefixes as evidence and parse the following operation. This addresses fronted table context, an undecided title before composition, and a tone instruction before rewriting.
- Replace broad metadata keyword matching with complete-clause checks. Metadata words inside an unknown instruction no longer suppress that instruction.
- Expose a clause-level coverage ledger identifying headers, context, operations and unrecognized fragments. It is not proof of exhaustive semantic coverage or a character-by-character parse.

## Verification and results

21 test methods pass: all 12 earlier implementation checks plus nine new completeness methods covering reversed output order, unknown items, count mismatches, preserved source data, same-family outputs, metadata words and ordinary reasoning choices. Unknown deliverables deliberately produce unresolved; that is a separate internal state, not an inferred clarification reason.

| Observed development metric | Previous extractor | Revised extractor, final run |
| --- | ---: | ---: |
| Correct action | 47/52 | 52/52 |
| Correct reason | 47/52 | 52/52 |
| Exact requested-operation signature | 37/52 | 42/52 |
| Correct data-origin field | 48/52 | 48/52 |
| Correct context field | 47/52 | 50/52 |
| Correct commitment field | 48/52 | 52/52 |
| Execution errors | 0 | 0 |

All five original action failures are fixed, including the missed poem alongside a Python checker. There are no final action regressions against the previous extractor on these 52 cases. Ten operation-signature mismatches remain: a correct decision does not establish a fully correct semantic frame. Signature comparison checks requested task/capability/commitment/negation multisets, not artifact identity, all relation correctness or exact span alignment.

Two regression runs are disclosed. The first revision fixed the five original failures but introduced an unnecessary unresolved result for a fare recommendation because it split "the bus or the tram" as deliverables. That run scored 51/52. Its full bound input snapshot is preserved under `development-check-run1/inputs`. A narrow segmentation correction and a new regression test restored this ordinary option choice. The second run scored 52/52. This is iterative development using observed data, not an untouched validation score; both runs are retained and neither is overwritten. Classifier parameters, learned models and thresholds were not tuned.

## Remaining limitations

The extractor is still bounded, rule-based and opt-in. Recognition can miss complex or indirect instructions. Explicit-list splitting can conservatively abstain on punctuation or conjunctions inside an item. Noun-phrase modifiers are bounded; list counts can be ambiguous when supporting substeps are counted as outputs. The coverage ledger and count checks detect particular dropped-item errors, not all missing operations. Scope-level ambiguity can produce clarification without extracting all alternatives, and those fragments are marked separately as scope context. No general semantic-completeness or real-world accuracy claim is made. No promotion or integration is warranted from this regression alone.

## Run locally

```powershell
python -m unittest discover -s backend/candidates/clarification_scope_stage3 -p 'test_*.py' -v
python backend/candidates/clarification_scope_stage3/analyze.py --text "Two independent outputs: a lake poem and a Python prime checker."
python backend/candidates/clarification_scope_stage3/analyze.py --text "Two independent outputs: a blorb and a Python checker."
```

The first example clarifies multiple task families. The second remains unresolved and exposes the unknown item. No working-router call or model selection occurs. Read the saved development runs instead of rerunning their harness; it refuses to overwrite either directory.

## Evidence and preservation

`comparison.json` lists fixed cases and remaining extraction mismatches. `annotations.json`, `policy.py` and `scope_contract.py` are unchanged copies from the previous isolated stage. `run-binding.json` binds the final regression inputs; the first binding is stored with its input snapshot. `manifest.json` hashes this package, and `preservation.json` records every pre-existing project file except version-control internals and generated Python caches. Preservation was checked before and after the work.

All work is local Python standard library. No training, paid service, UI edit, integration, original classifier/threshold/selector change, or frozen v3 rerun occurred. Existing historical evidence and uncommitted work remain unchanged. Next: review the remaining semantic-frame mismatches and arrange separate fresh validation before considering integration. These 52 cases remain observed development evidence permanently.
