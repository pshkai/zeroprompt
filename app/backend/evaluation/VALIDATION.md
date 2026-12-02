# V3 pre-freeze validation complete

Status: validated and ready to freeze under a disclosed single editorial review. Not frozen. No router, baseline, rehearsal or evaluation execution occurred during validation.

## Authorized method

The user explicitly selected “Use a disclosed editorial review.” PROTOCOL.validated-v3.md and LABELING-RULES.validated-v3.md supersede the earlier two-person review requirement for this evaluation. This is a pre-evaluation method amendment, not a claim that independent annotation occurred. The same assistant participated in drafting and review; human reviewer and adjudicator fields remain null. No inter-rater agreement or independent validation claim is made.

## Completed checks

- Re-read all 120 prompts with their proposed labels and item-specific rationales. All categories were accepted without changes. Checked writing versus source compression, code versus a textual answer, media execution versus code-only generation, source-quoted instructions, missing context, unresolved alternatives and distinct requested deliverables.
- Verified exact ID coverage, 120 aligned request/key/review records, nonempty English prompts, valid category/action/task mappings and the planned 20/20/20/20/15/15/10 counts.
- Verified the separate request list has no label metadata, and normalized effective instructions have no internal duplicates.
- Verified all editorial overlap decisions are resolved and consistent with labels. This accepts the declared within-task design; it does not assert unfamiliar intent families or statistical independence.
- Verified every original candidate-manifest file, including v3 requests, the original proposed key, training, model artifact, runtime, profiles and frontend. Their hashes are unchanged.
- Bound the accepted key and revised rules/protocol to a separate validated candidate manifest. Preserved all original candidate files and manifests.
- Ran six in-memory negative checks: wrong action, duplicate ID, invalid category, fabricated human attribution, changed prompt and label metadata in the request list were all rejected. These test the validator only, not router performance.

The original lexical audit has no exact or flagged lexical overlaps. Its unchanged file hash was checked; lexical checks remain insufficient to establish semantic independence. All known task-family decisions are recorded in overlap-decisions.v3.json.

## Current authoritative files

- requests.v3.json: unchanged 120 requests.
- labels.v3.validated.json: accepted editorial key; final_category is populated and provenance disclosed. labels.v3.json remains the original proposed key.
- label-validation.v3.json: per-request accepted category, rationale and prompt hash.
- PROTOCOL.validated-v3.md and LABELING-RULES.validated-v3.md: active protocol/rules.
- validated-candidate.v3.json: accepted package hashes; frozen=false and evaluation_run=false.
- validation-results.v3.json: successful structural/integrity and negative-check results, not model evaluation metrics.

Repeat the read-only check from the repository root:

```powershell
python backend/evaluation/validate_v3.py
```

The old check_freeze_candidate.py deliberately still reports the old independent-human requirement as incomplete. It validates the preserved historical candidate. Use validate_v3.py for the now-authorized method; do not modify old records to manufacture approval.

## Next step

Freeze the validated package only when instructed, retaining its provenance and immutable hashes. Baseline implementation and selector-scenario arithmetic remain separate later work to validate on development inputs before scoring. Do not use these 120 requests for training or tuning. All work remains local and free; UI and runtime are unchanged.
