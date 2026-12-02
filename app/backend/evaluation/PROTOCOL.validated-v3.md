# Router evaluation protocol v1 — Step 3

Status: label validation complete by disclosed single editorial review, authorized by the user. No independent human annotation is claimed. Final freeze and evaluation have not occurred. All operations use local files, installed Python and the existing loopback API. Preserve the current UI. No provider APIs, payments, hosted services, installs or external datasets are required.

## Questions and limits

Measure (1) supported-task identification and appropriate clarification, (2) constraint/policy correctness independently of classification, and (3) end-to-end consistency and router latency. The small authored sample does not establish real-world accuracy. Illustrative profiles cannot establish actual model suitability, answer quality, provider latency or real monetary savings. Prepared sample answers are excluded from scoring.

## Dataset and freeze

The candidate set has 120 shuffled requests: 20 each writing, summarization, reasoning and coding; 15 ambiguous; 15 unsupported; 10 multiple_tasks. Source-containing and topic-confounding requests are included. requests.v3.json contains no proposed class labels; labels.v3.validated.json is the separate annotation key. Shuffling used a fixed seed of 20261128; order is not category-based.

Use LABELING-RULES.validated-v3.md and the completed editorial validation record in VALIDATION.md. Run `python backend/evaluation/audit_dataset.py` for structural/lexical checks only. This script never imports or executes the router. Inspect flags manually; zero exact duplicates is not proof of independence. Existing training, probes, demonstration cases and unit-test inputs remain development-only and cannot count as final cases.

Freeze approved requests, labels, protocol, classifier artifact, thresholds, scope rules, selector, profile validation, server, catalog and profile manifests by SHA-256. baseline-manifest.json records the pre-evaluation implementation and draft data hashes now; it is not an approved final freeze. After validation, create a separate final manifest, preserve this draft record, and require hashes to match before each run. Keep the current .45 score and .15 margin thresholds; no tuning on this set. Record Python/OS/hardware and all commands in run metadata.

If changes are needed after viewing results, declare this set development evidence and obtain a fresh reviewed set for another final claim. Never rerun edited expectations and report the improved result as the original held-out score. All malformed responses, HTTP failures and exceptions remain in the denominator as system failures; do not quietly discard cases.

## A. Classification and clarification

Run each approved request once for content scoring, with identical raw text for every system. The main end-to-end request uses /ui/route, quality priority, budget 0.050 USD, 500 reserved output tokens, all catalog models enabled, all origins and no manual model. No task_override. Score classification.task separately from selection so an eligibility failure is not counted as successful routing.

Use a 5-column prediction view: writing, summarization, reasoning, coding, clarification (plus a separate system-error column if needed). Report the four supported gold rows separately; show each of the three clarification gold subtypes separately too. Scores/confidence are uncalibrated decision scores, not probabilities of correctness.

| Metric | Exact denominator and convention |
| --- | --- |
| Supported task accuracy | Correct task decisions / 80 supported requests. Wrong task, clarification or system failure is incorrect. |
| Per-task precision | Correct predictions of that task / all predictions of that task across 120 requests; challenge cases wrongly accepted count as false positives. |
| Per-task recall | Correct predictions of that task / its 20 gold requests. Abstention is a false negative. |
| Task macro-F1 | Unweighted mean F1 across the four tasks. A label with no predictions gets precision/F1 0; explicitly flag the convention. |
| Supported coverage | Supported requests assigned any of the four tasks / 80. |
| Accepted-task accuracy | Correct task assignments / supported requests assigned a task. If none are assigned, report N/A, not 100%. |
| Clarification recall | Correct clarification actions / 40 clarification-required requests; also report 15/15/10 subtype denominators. |
| Unnecessary clarification | Supported requests receiving clarification / 80. |
| Incorrect acceptance | Clarification-required requests assigned a supported task / 40. Report system errors separately; error is not correct clarification. |
| Overall action-and-task correctness | Correct supported task assignments plus correct challenge clarifications / 120; a sample-design-dependent summary, not a population estimate. |

Show raw numerators and denominators with percentages. Include Wilson 95% intervals for main proportions; avoid narrow precision or strong significance claims with this sample. For macro-F1, a point estimate and confusion counts suffice. Inspect false routes, missed clarification and unnecessary clarification separately after scoring. Reason-code subtype accuracy is secondary: asking for clarification is the primary desired action even if the subtype explanation differs.

## B. Predeclared local baselines

Compare on exactly the same frozen set; baseline code must be defined and hashed before any predictions are viewed.

1. Keyword baseline: inspect only instruction text before SOURCE:, lowercase and tokenize words. coding triggers: code, python, javascript, sql, function, debug, refactor, css, regex, executable. summarization: summarize, summarise, summary, recap, digest, gist, extract, condense, compress. reasoning: calculate, compare, infer, assess, evaluate, solve, arithmetic, ratio, tradeoffs. writing: write, draft, compose, rewrite, reword, poem, caption, polish. Select the class with most distinct matched triggers; break ties coding, summarization, reasoning, writing. With zero matches default to writing. No scope guard or confidence threshold. This is intentionally simple, not a historical reproduction of the original browser classifier.
2. Learned-only baseline: use the frozen vectorizer and classifier weights directly, bypass scope_guard. Retain the same SOURCE: convention, .45 threshold and .15 margin; retain the existing missing-feature/uncertainty handling. Do not call Classifier.predict unchanged, because it includes the scope guard. Verify baseline plumbing using development cases only.
3. Full hybrid: unchanged current scope checks plus learned classifier. Use the same input text and thresholds.

Report paired outcome differences: how many cases the hybrid fixes and how many it worsens relative to each baseline, broken down by category. Do not choose a new baseline or tune its vocabulary after seeing held-out results.

## C. Selector policy scenarios (separate evidence)

Before executing this suite, author and hand-review a scenario ledger with concrete inputs, expected eligible IDs, exclusions, winner, winning rule and calculation. Use direct select_model with a known task to isolate it from the classifier. Existing 48 implementation tests remain regression evidence, not 48 new independent evaluation observations.

Prepare at least 24 scenarios: budget below/equal/above a boundary (3); enabled subset and empty subset (2); all/us/china plus unknown origin exclusion (4); context exact boundary and one token beyond (2); eligible/disabled/overbudget manual choice (3); no eligible candidates (1); quality/balanced/economy (3); each tie-break stage cost/fit/time/stable ID (4); invalid profile exclusion and invalid release (2). Crafted tie fixtures and unknown-origin fixtures must be marked synthetic and remain separate from immutable catalog releases. Also retain existing zero-cost regression checks.

Calculate estimates independently with Decimal: input tokens = ceil(Python character count / 4) + 100; output reservation = 500 unless the scenario explicitly changes it; estimated cost = (input tokens * input rate + reserved output * output rate) / 1,000,000. Check exact budget equality and context equality are eligible. Apply frozen policy weights/normalization and nine-decimal score comparison as written in SELECTION-POLICY.md, then cost, fit, time and stable ID tie-breaks. Expected output must not be generated by calling the production selector. Before executing selector scenarios, record a separate disclosed editorial arithmetic review; do not imply an independent human review occurred.

Acceptance criterion: zero observed hard-constraint violations, zero silent substitutes for blocked manual choices, correct expected decisions in every specified scenario, and explanations consistent with recorded evidence. Report the scenario count and any failures rather than generalizing zero failures to all possible inputs. A release failure is exercised in a disposable copy or mock, never by damaging the active profiles.

## D. End-to-end and timing

For the 120 main requests, record request ID, HTTP status, classification, effective task, task source, final status, winner, profile/policy versions, release checksum, exclusions and explanation. A supported correct end-to-end route must have the correct task and an eligible winner consistent with independently checked policy; a clarification case must stop before selection. Validate explanation numbers/rules against recorded fields. Do not call an automatically generated comparison against the same selector an independent oracle.

Content scoring uses one decision per case; repeated timing runs do not enlarge sample size. After the scored run, warm the server with 10 development requests, then time three passes of the same 120 requests in the fixed saved order using a monotonic high-resolution clock around the complete local HTTP round trip. Report median and nearest-rank p95 (sorted element ceil(.95*n)), sample count, failures, hardware and Python version. Report initialization and the first cold request separately. Compare decision fields across the three passes; exclude latency/timestamps from equality. This measures routing only, not answer generation or the profiles' modeled provider times. No latency target is claimed in advance without a user requirement.

## Outputs and execution boundary

Future evaluation output: immutable run metadata, per-request raw results, metric summary, confusion table, baseline comparisons, selector ledger/results and a short failure analysis. No UI edits are needed. Do not export private user chats; this set uses synthetic prompts only.

Current delivery stops at validated labels, the revised protocol, integrity checks and a validated candidate manifest. No held-out prediction or evaluation score has been produced. Next: final freeze when requested, then implement and verify the evaluation harness on development inputs before running the held-out set. Course Steps 4 and 5 are not started.

## Authorized validation method and limits

The user explicitly chose “Use a disclosed editorial review” instead of two independent human annotations. This pre-evaluation amendment replaces that requirement throughout this protocol; it does not claim a second reviewer or inter-rater agreement. The same assistant involved in drafting has reviewed all 120 labels and rationales, so correlated author/reviewer bias remains. Do not calculate human agreement or represent these labels as independently validated ground truth. Report the provenance alongside future performance results.

The validated key is labels.v3.validated.json. Its final_category is the editorially accepted category; human reviewer and adjudicator fields stay null. Requests remain byte-identical to v3. Treat all 120 cases as a synthetic within-task sample with the family strata in overlap-decisions.v3.json, not independent unseen-intent examples. Selector scenario construction and baseline implementation remain separate later work; this validation does not assert that either has run or passed.
