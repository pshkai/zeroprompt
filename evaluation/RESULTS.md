# Exam release 1.1: current results

One current implementation and evaluation. No tuning after scored validation. Cases are AI-assisted and authored, with editorial review rather than independent human agreement. Training contains 256 examples; known development regressions are labeled separately and are not presented as fresh accuracy.

## Intent recognition

60 requests: 48 supported (12 per task) and 12 challenges. Router **55/60 (91.7%)**, keyword baseline **32/60 (53.3%)**. Supported correctness **43/48**; five supported fallbacks. All 12 challenges went to general. Accepted supported decisions were all correct, but that conditional figure excludes the five fallbacks.

A post-run audit found three exact unit-test overlaps (intent-50, intent-59, intent-60). Excluding these produces **52/57 (91.2%)** versus **32/57 (56.1%)**. All original records remain; this is not a wholly independent held-out benchmark. No exact training or known 40-case development duplicates were found; related semantic families remain.

Remaining fallbacks: scene invention, photo-caption generation, incident synopsis, corrected-location restatement and a fraction question. Their scores were not used to tune this release.

## Live execution

24 predeclared cases: 12 manual model selections, four Auto tasks, two clarification requests, two unsupported actions and four constraint/error cases. **24/24 workflows**, **20/20 generated answers**, **19/20 strict answer checks**, **4/4 expected blocks**, **4/4 Auto task labels**. All 12 mapped models returned an answer. Conservative generation cost: **$0.031919611**.

Fable used an explicit $0.10 per-request budget; other defaults were $0.05. OpenAI $2 and OpenRouter $1 cumulative caps were unchanged. Budget errors now explain the reservation and limit; they never automatically increase spending or switch models.

The one strict failure (live-17) was: “Sure — please paste the text you want improved.” It requests the missing item, but is not a question and failed the predeclared question-mark check. The original 19/20 score remains. Semantic clarification quality requires a richer rubric.

## Fixes and limits

Operation-focused features, source/format boundaries and 64 additional authored training examples improve development coverage. The 0.45 confidence and 0.15 margin thresholds remain unchanged. Missing-referent checks are anchored to complete requests. Task cues are features with learned weights, not forced class overrides.

Raw-code formatting removes only a single outer Markdown fence when explicitly requested. Original text and a normalization label remain in execution evidence. The code body is not rewritten or verified. Typed JSON checks and Unicode apostrophe normalization address checker errors. Narrow assertions are not independent semantic grading, a safety benchmark or proof of optimal model choice.

## Evidence

`protocol.json` contains the exact expectations and budgets; `manifest.json` binds backend/data and harness bytes before scoring. `intent.json` and `live.json` contain every result. `overlap-audit.json` discloses exact unit-test overlap. Root `verify_saved_results.py` recomputes saved summaries without paid generation. No older implementation, model snapshot or evaluation run is distributed.
