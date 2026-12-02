# Evaluation v3 — freeze preparation

Status: editorial overlap decisions resolved; candidate files prepared for freezing. Not frozen. No evaluation or router predictions run. Independent team annotation has not been performed or represented as complete.

## Resolved decisions

The evaluation target is generalization to new requests within the four existing task categories, plus clarification. It is not generalization to unseen intent families. Shared class vocabulary and known scope boundaries are permitted coverage, but a close reuse of a concrete development template is replaced. Changes to names, numbers or SOURCE content alone are insufficient. This standard resolves the earlier choice between within-family coverage and an impractical claim of entirely disjoint task families.

The seven specifically flagged items were replaced: eval-007 (SQL hierarchy traversal instead of aggregation), eval-048 (explicit withdrawn-status extraction instead of interview abstract), eval-084 (defined glossary pairs instead of incident facts), eval-067/097/105 (actual image restoration, mesh conversion and audio cleanup instead of media creation), and eval-083 (constrained riddle instead of apology). The closely related video-creation case eval-009 became actual video editing.

Ten ambiguous prompts now cover unresolved alternatives or absent context instead of generic help requests. Five multiple-task prompts now express distinct deliverables or separate sentences instead of only conjunctions. In total, v3 revises 23 prompts from v2 and retains 97. All labels and category counts remain unchanged. Every changed label rationale was reviewed; alternatives explicitly awaiting a choice are ambiguous, whereas independent deliverables explicitly requested together are multiple_tasks.

`overlap-decisions.v3.json` records a disposition for all 120 cases, with zero open editorial overlap issues. `semantic-revisions.v3.json` preserves old/new text and reasons. V1 and v2 request/key files and their review records remain intact. Neither lexical similarity nor this single editorial review establishes statistical independence or independent human agreement.

## Fixed composition and analysis strata

| Category | Count | Additional reporting |
| --- | ---: | --- |
| Writing | 20 | Existing task label |
| Summarization | 20 | Existing task label |
| Reasoning | 20 | Existing task label |
| Coding | 20 | Existing task label |
| Ambiguous | 15 | 5 unresolved alternatives, 3 missing antecedents, 7 missing operations |
| Unsupported | 15 | 4 actual media transformations, 11 external access/execution requests |
| Multiple tasks | 10 | 5 separate deliverables, 5 conjoined operations |

Keep all primary denominators and metrics in PROTOCOL.md. Report these additional strata descriptively without selecting cases after seeing results. Counts are small; do not treat clustered synthetic examples as a representative sample of real users. Requests after SOURCE: are excluded from classifier features, so different source facts do not establish instruction novelty.

## Freeze package

- `requests.v3.json`: 120 shuffled prompts without labels or family metadata, for blind annotation.
- `labels.v3.json`: proposed keys and rationales. Human reviewer/adjudicator/final-category fields remain blank.
- `overlap-decisions.v3.json`: complete editorial dispositions and reporting strata.
- `dataset-audit.v3.json`: structural/lexical audit, not performance.
- `freeze-candidate.v3.json`: hashes binding these candidate files, protocol/rules, audit tools and current protected runtime/UI. This is a draft manifest, not an approval or completed freeze.
- `check_freeze_candidate.py`: read-only package verification. It imports no project modules and makes no requests.

From the repository root, run:

```powershell
python backend/evaluation/check_freeze_candidate.py
```

This checks candidate integrity only. It does not run classification, the selector, baselines, rehearsal or evaluation. Its report distinguishes a valid editorial package from actual independent label approval.

## Remaining step before final freeze

The earlier protocol requires two independent annotations and adjudication. That evidence does not exist yet. The requested editorial work is complete; do not replace missing human evidence with invented reviewer names or claim agreement from proposed labels. Team members should annotate requests.v3.json without opening the label-bearing review/key, then record their actual categories and decisions. Those edits legitimately change draft hashes; preserve this candidate manifest and create a new final manifest after adjudication rather than silently changing it.

If the team explicitly elects to use a single editorial key instead, amend the protocol to disclose that limitation before freezing; do not call it independently validated. No additional template decisions remain deferred to the team. Its remaining role is label validation under the recorded protocol, not repeating this editorial cleanup.

When instructed to freeze an accepted key, create a separate immutable final manifest with actual approval provenance, verify all hashes, and preserve the candidate versions. Then implement and validate the evaluator on development inputs before any held-out predictions. For now, no final freeze or evaluation is authorized by this preparation step. UI, classifier, thresholds, training and model profiles remain unchanged; no services or spending are required.
