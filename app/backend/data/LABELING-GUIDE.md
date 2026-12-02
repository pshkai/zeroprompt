# Training-example review and labeling guide

Revision: November 28, 2026. Status: assistant-reviewed; team review pending.

## Label the operation, not the subject

| Label | Include | Boundary |
| --- | --- | --- |
| writing | Compose new prose, edit grammar, change tone, expand ideas, draft scripts or captions | Shortening for style while retaining detail is editing; extracting central information is summarization |
| summarization | Source-faithful compression, recaps, extraction of already-stated facts, decisions or actions | Do not label new recommendations, verification or inference as summarization |
| reasoning | Calculate, infer, compare options, assess arguments, solve constraints | A program implementing that calculation is coding; a recap of someone else's argument is summarization |
| coding | Create, debug, refactor, translate, test or explain executable code | Prose about a software product or an invitation to a programming event is writing |

Examples:

- “Write an email asking a developer to investigate a bug” -> writing.
- “Fix the bug in this Python function” -> coding.
- “Summarize the supplied explanation of an algorithm” -> summarization.
- “Explain why this recursive function never terminates” -> coding.
- “Compute a discount without writing a program” -> reasoning.
- “Implement a function that computes a discount” -> coding.
- “Write a narration script for a video” -> writing.
- “Generate an actual video” -> outside these four categories.

## Ambiguity and missing context

Do not force unrelated multiple outputs into a single label. “Summarize the report and build a calculator app” needs clarification or later task decomposition. Generic commands such as “Do it” also need clarification.

Missing source content is different from uncertain task intent: “Summarize the attached report” is a clear summarization request even if the report is not supplied yet. This classifier identifies intent, not whether execution has enough information.

Out-of-scope image/audio/video creation, real-world actions and unrelated tasks stay outside supervised four-class training. They belong in development diagnostics. Do not label an image request as writing merely because the model predicts writing. There is no fifth learned class. A later rule-based scope guard now intercepts selected unsupported patterns; it is not a general semantic detector.

The SOURCE: convention separates supplied content from instructions. Label from the instruction. Source text is excluded by the feature extractor. Negation and mixed requests can still confuse the model; examples do not establish reliable semantic understanding.

## Dataset changes

The original 96 labels were retained after review. Five instructions were clarified to reduce annotation ambiguity:

- writing-10: grammar and punctuation editing, explicitly without shortening.
- summarization-07: retain central facts and drop minor details.
- reasoning-16: infer a cause from supplied observations and justify it.
- coding-07: explicitly refactor a Python method.
- coding-18: repair a Python function to pass a unit test.

Added 96 examples, 24 per class, for 192 total. Additions cover conversational phrasing, concrete situations, technical topics requiring prose, code that performs language/arithmetic tasks, source-faithful extraction, editing versus summarizing, British “summarise” and “TLDR”.

Metadata records provenance and review status. These are synthetic AI-assisted development requests, not independently collected user requests. Existing semantic similarities remain: balanced counts and absence of duplicates do not guarantee coverage or independence.

## Team review procedure

Read the request before looking at its label. Ask:

1. What output or operation does the user actually want?
2. Is one task clearly primary, or should the request be excluded as ambiguous?
3. Does the label follow the table above, even when topic words suggest another class?
4. Is the request natural, varied and distinct from existing examples?

If members disagree, record the disagreement and clarify or exclude the example. Do not copy a wrong model prediction into the ground-truth label. Team approval has not been assumed.

Keep development probes separate. Do not move failed probes into training just to increase the reported score. Fresh final evaluation data must be created separately; all examples and diagnostics in this folder are developer-visible and ineligible as untouched final evaluation cases.

## Historical data-only development result

The same 32 developer-visible probes were recorded before changing the training data. Classifier algorithm, thresholds and hyperparameters were unchanged; the model was retrained on the revised data.

| Diagnostic | Before | After |
| --- | --- | --- |
| Correct classification, supported tasks | 18/24 | 19/24 |
| Clarification, supported tasks | 6/24 | 5/24 |
| Incorrect accepted label, supported tasks | 0/24 | 0/24 |
| Clarification, ambiguous/out-of-scope probes | 3/8 | 4/8 |
| Incorrect accepted label, ambiguous/out-of-scope probes | 5/8 | 4/8 |

These small, authored, developer-visible diagnostics are not a generalization benchmark or a course Step 3 evaluation. Do not present the fractions as real-world accuracy.

At the end of the data-only revision, remaining accepted errors included mixed summarization/app-building, actual painting creation, restaurant booking and animated video creation. The subsequent scope guard intercepts those four cases: all eight challenge probes now receive clarification, while the five supported abstentions remain. development_review.json reflects the current pipeline, records the scope version and hash, and compares it with the original pre-data-revision baseline. See the backend README for the later scope revision; the table above records only the historical data revision.

Reproduce from the repository root:

```powershell
python backend/hybrid_router.py train
python backend/review_data.py
python -m unittest discover -s backend/tests -v
```

The audit checks unique IDs, normalized effective-instruction duplicates, class balance, metadata and exact overlap with diagnostics. It verifies that the probe set matches the baseline hash. It does not detect every semantic near-duplicate. No paid calls, external datasets or hosted services are involved. Docker is optional; native standard-library Python was sufficient for these checks.
