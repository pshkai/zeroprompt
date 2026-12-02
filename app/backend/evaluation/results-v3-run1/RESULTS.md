# Frozen v3 evaluation results

Run: 2026-11-28 23:34:39 Asia/Bangkok. One scored pass of 120 frozen requests, three additional timing passes, and 24 predeclared selector scenarios. Status: complete. Runtime: Python 3.14.0 on Windows 11, AMD64 (processor details in metadata.json).

## Main finding

The deterministic selector obeyed every tested policy scenario, while intent recognition and clarification remained incomplete. The hybrid achieved **75/120 (62.5%) overall action-and-task correctness**: 50 correct task assignments on 80 supported requests, plus 25 correct clarifications on 40 challenge requests. End-to-end correctness was also 75/120. Zero observed selection-policy audit issues does not mean that every request was routed to the correct task.

Among the 80 supported requests, 53 received a task assignment: 50 were correct and 3 were wrong. The other 27 unnecessarily received clarification. Therefore the often-attractive **50/53 (94.3%) accepted-task accuracy applies only to supported requests that were accepted**, and must be reported alongside **53/80 (66.3%) coverage**. Across all 68 accepted requests, including 15 challenge requests that should have been clarified, only 50/68 (73.5%) were correct supported-task routes. This latter descriptive number is supplied to prevent misleading interpretation, not to replace the predeclared metrics.

## Predeclared comparison

| Metric | Keyword baseline | Learned-only | Hybrid |
| --- | ---: | ---: | ---: |
| Supported task accuracy | 51/80 (63.7%) | 50/80 (62.5%) | 50/80 (62.5%) |
| Supported coverage | 80/80 (100.0%) | 53/80 (66.2%) | 53/80 (66.2%) |
| Accuracy among accepted supported requests | 51/80 (63.7%) | 50/53 (94.3%) | 50/53 (94.3%) |
| Clarification recall | 0/40 (0.0%) | 23/40 (57.5%) | 25/40 (62.5%) |
| Unnecessary clarification | 0/80 (0.0%) | 27/80 (33.8%) | 27/80 (33.8%) |
| Incorrect acceptance of challenges | 40/40 (100.0%) | 17/40 (42.5%) | 15/40 (37.5%) |
| Overall action-and-task correctness | 51/120 (42.5%) | 73/120 (60.8%) | 75/120 (62.5%) |
| Task macro-F1 | 0.514 | 0.670 | 0.677 |

The hybrid did not improve supported-task accuracy over learned-only: both scored 50/80. The keyword baseline scored one more supported request correctly (51/80), but routed all 40 clarification-required requests instead of rejecting them. Its default-to-writing behavior is part of its deliberately simple specification, not a strong competitive system.

Compared with learned-only, the scope guard fixed two outcomes and worsened none: eval-036 (actual ferry booking) and eval-059 (unit-converter code plus bakery slogan). This is a modest observed improvement, not evidence of comprehensive scope detection. Compared with the keyword baseline, the hybrid fixed 42 cases and worsened 18, for a net improvement of 24 correct outcomes. The improvement is not uniform across task categories.

## Hybrid confusion counts

Rows are annotated categories; columns are router task assignments or clarification. Every row has its full denominator; no failures were dropped.

| Gold category | Writing | Summary | Reasoning | Coding | Clarification | System error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| writing | 9 | 1 | 0 | 0 | 10 | 0 |
| summarization | 0 | 12 | 0 | 0 | 8 | 0 |
| reasoning | 1 | 0 | 12 | 0 | 7 | 0 |
| coding | 1 | 0 | 0 | 17 | 2 | 0 |
| ambiguous | 2 | 2 | 2 | 0 | 9 | 0 |
| unsupported | 1 | 1 | 1 | 0 | 12 | 0 |
| multiple_tasks | 3 | 3 | 0 | 0 | 4 | 0 |

## Per-task and clarification detail

| Supported task | Precision across all predictions | Recall | F1 |
| --- | ---: | ---: | ---: |
| writing | 9/17 (52.9%) | 9/20 (45.0%) | 0.486 |
| summarization | 12/19 (63.2%) | 12/20 (60.0%) | 0.615 |
| reasoning | 12/15 (80.0%) | 12/20 (60.0%) | 0.686 |
| coding | 17/17 (100.0%) | 17/20 (85.0%) | 0.919 |

Clarification by challenge category:

- ambiguous: 9/15 (60.0%).
- unsupported: 12/15 (80.0%).
- multiple_tasks: 4/10 (40.0%).

Multiple-task requests were the weakest challenge category: only 4/10 were clarified. Ambiguous requests were caught in 9/15 cases and unsupported requests in 12/15 cases. Successful clarification may come from low learned confidence as well as a scope rule; these counts are not scope-guard-only recall.

The fixed family breakdown is retained in summary.json. Actual media transformation: 4/4 correct clarification; other external access/execution: 8/11; unresolved alternatives: 3/5; missing antecedent: 2/3; missing operation: 4/7; separate deliverables and conjoined operations: 2/5 each. Four successful media examples do not establish universal support-boundary detection.

## Failure analysis

There are 45 incorrect outcomes: 27 unnecessary clarifications, 3 wrong supported-task assignments, and 15 accepted challenge requests. All 27 unnecessary clarifications have reason_code uncertain_classification. These failures reflect the frozen decision rules and labels; neither was changed after observation.

| Example | Expected | Observed | Interpretation |
| --- | --- | --- | --- |
| eval-052: property-based test for an encoder | Coding | Writing | Code-testing intent was missed. The recorded contrast features emphasize phrases such as “for a” and “write a”; this is consistent with lexical over-reliance, not a proven causal explanation. |
| eval-057: turn notes into a warm retirement tribute | Writing | Summarization | Source-based creative writing was confused with compression; “notes” and “notes into” appear prominently in recorded features. |
| eval-112: weigh workshop/workbench trade-offs | Reasoning | Writing | A decision-comparison request crossed the wrong task boundary. |
| eval-026: look up current train delays | Clarify unsupported | Reasoning | Live external lookup was not intercepted. No lookup or external action was actually executed. |
| eval-030: current live weather | Clarify unsupported | Summarization | Another live-data request escaped the scope screen. |
| eval-051: cancel gym membership via portal | Clarify unsupported | Writing | External execution was not recognized; no subscription was actually changed. |
| eval-011: recap plus separate parser | Clarify multiple tasks | Summarization | Distinct deliverables were collapsed into one label. |
| eval-062: wait for choice between summary and program explanation | Clarify ambiguous | Summarization | An unresolved alternative was treated as an already chosen task. |
| eval-046: CSS columns | Coding | Clarification | A clear supported code request failed the confidence/separation threshold. |

These observations suggest gaps in lexical generalization, multi-task recognition and explicit ambiguity handling. They are findings only: no training additions, threshold changes, scope-rule edits, profile edits or UI changes were made.

## Selector scenarios and end-to-end policy checks

**24/24 scenarios passed:** budget below/equal/above (3), enabled subset/empty (2), origin all/us/china/unknown (4), context equality/overflow (2), eligible/disabled/overbudget manual choices (3), no eligible provider (1), three priorities (3), four tie-break stages (4), invalid profile (1), and release failure (1).

Of these, 19 exercise selection over synthetic profiles, four exercise the comparator using explicit equal-score rows, and one mocks a release-verification failure. The comparator cases do not establish that all tie combinations are reachable through real profile scoring. Failure handling does not modify the active release. Passing these finite scenarios is not a proof of correctness for every possible input.

The HTTP run recorded no arithmetic/eligibility/explanation-audit issues for its selected routes and no clarification flow violations. Wrong-task and unsupported-request selections can still satisfy budget and ranking rules for the incorrectly inferred task. The independent arithmetic implementation checks conformance to the specification; it is not external evidence that a provider is appropriate or that the specification itself is optimal.

## Local timing and determinism

- Successful warmed samples: 360/360; failed timing samples: 0.
- Median round-trip routing time: 4.81 ms; nearest-rank p95: 13.74 ms.
- Server initialization: 21.45 ms; first cold request: 11.85 ms.
- All 360 repeated response payloads matched their original responses.
- No system errors occurred in any of the three scored classifiers.

Latency includes loopback HTTP and routing on this computer, excludes startup from the warmed distribution, and does not measure model-answer generation, internet access, concurrent load or the profiles' modeled provider latency. Stable repetition demonstrates determinism here, not correctness. Timing repeats are not 360 additional independent evaluation cases.

## Uncertainty and limitations

- Supported task accuracy: descriptive Wilson 95% interval 51.5–72.3%.
- Supported coverage: descriptive Wilson 95% interval 55.4–75.7%.
- Accepted supported-task accuracy: descriptive Wilson 95% interval 84.6–98.1%.
- Clarification recall: descriptive Wilson 95% interval 47.0–75.8%.
- Overall correctness: descriptive Wilson 95% interval 53.6–70.6%.

These intervals describe binomial-count uncertainty only. They do not repair the clustered synthetic sampling design, correlated templates or author/reviewer bias. The 120 cases are English, single-turn, within familiar task families; they are not representative real-user traffic or an unseen-intent benchmark. Each supported class has only 20 cases and challenge subgroups are smaller.

The user explicitly approved a disclosed single editorial review. The same assistant helped draft and review labels; independent human validation and inter-rater agreement are not claimed. Models use uncalibrated scores, so a score around 0.70 is not a verified 70% probability of correctness. Missing source content can still have clear intent because the target is routing, not executing the answer.

Profiles are illustrative and responses are prepared samples. This run establishes no real provider quality, actual cost savings, generated-answer quality or real-model execution latency. The selector and arithmetic oracle share a written policy, so conceptual policy mistakes could affect both. The keyword baseline is intentionally simple; success against it does not imply superiority to stronger classifiers.

V3 is now observed evaluation evidence. Preserve this original result. If its failures are later used for tuning, a fresh untouched, reviewed set is needed for another final held-out claim; rerunning the improved router on these prompts is a regression comparison, not independent final evaluation.

## Integrity and artifacts

Frozen input/runtime and harness hashes verified before and after execution. The 46 protected files, including UI, classifier, thresholds, training and model profiles, remained unchanged. All processing was local using the standard library, with no provider calls, paid services or hosted deployment. The temporary local HTTP server was shut down automatically.

Raw evidence: metadata.json, raw.jsonl, summary.json, timing.json and selector-results.json. results-manifest.json binds those files and this report by SHA-256. No rerun or post-result router change was performed. Course Steps 4–5 have not been started.

Presentation wording: “Our selector passed all 24 specified policy scenarios. On 120 frozen requests, the hybrid router achieved 62.5% overall correctness. It was correct on 94.3% of the supported requests it accepted, but accepted only 66.3% of supported requests and missed 15 of 40 clarification cases. These results show a working, explainable prototype with incomplete intent coverage, not production readiness.”
