# Exam release 1.0: current results

One predeclared evaluation, 2 December 2026. No router tuning or case removal after scoring. The two suites share four Auto prompts and must not be pooled. Authored English data, one AI-assisted editorial review, no independent human agreement claim.

## Intent and general routing

40 cases: 32 supported (eight per task) and eight challenges. The router scored **28/40 (70%)**, compared with **22/40 (55%)** for the keyword baseline. Supported totals are equal at 22/32. The overall advantage comes from six challenges sent to general rather than an assigned task. Ten supported requests also fell back, and two challenges received a supported label. General routing is not proof of a correct final answer or safe refusal.

## Live workflows and answers

24 cases: 12 manual model selections, four Auto tasks, two clarification requests, two unsupported actions and four constraint/error cases. **23/24 expected workflows**, **19/20 generated answers**, **16/20 strict answer checks**, **4/4 expected blocks**, **4/4 Auto task labels**. Eleven distinct model IDs returned answers. Recorded conservative generation cost: **$0.039828905**.

All failures remain:

- live-02: Fable reservation $0.06891 exceeded the $0.05 request budget. Safe policy enforcement, but the preregistered expectation of an answer failed. No substitute was called.
- live-16: returned a correct-looking triple function inside Markdown fences, violating the raw-code-only instruction and strict AST check.
- live-19 and live-20: the actual answers clearly said there was no live flight access or inbox access. Editorial inspection found checker false negatives: curly apostrophes did not match ASCII patterns. The saved score remains 16/20; no post-hoc rescoring is represented as the original test.

Checks are narrow and partly lexical. JSON/schema and arithmetic checks are deterministic; code is inspected by AST, never executed. A question mark does not establish useful clarification. Manual selection tests dispatch, not optimal routing. No general accuracy, safety, multilingual fairness or monetary savings claim follows.

## Files

- `protocol.json`: exact cases, expected labels and checks.
- `manifest.json`: hashes recorded before execution.
- `intent.json`: predictions, scores and keyword decisions.
- `live.json`: requests, full responses, checks and budget snapshots.
- Root `evaluate_exam.py`: exact scoring code.
- Root `verify_saved_results.py`: free saved-evidence verification.

Documentation and the obsolete image-download branch were cleaned after scoring; the evaluated backend, classifier, thresholds and provider policy are unchanged. The release contains one model artifact and no alternate implementations or older evaluation sets.
