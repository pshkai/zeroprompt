# Frozen v3 and local evaluation harness

## Current state

The user authorized freezing validated v3. The set is now frozen under frozen-v3/manifest.json, with byte-for-byte snapshots of 46 files in frozen-v3/files. This includes the 120 requests, accepted editorial key, labeling rules, protocol, model artifact, relevant runtime/profile files and existing frontend files. The frozen manifest records actual freeze time, authorization and the disclosed single-editorial-review method. The older documents inside the snapshot retain their original preparation status as historical evidence; the outer freeze manifest establishes the release state.

The snapshot is immutable by convention with SHA-256 verification, not an operating-system write lock or cryptographic signature. Do not overwrite it. A new dataset or runtime needs a new version and explicit review. The preflight compares both current original files and frozen copies to every recorded hash.

The held-out evaluation has NOT been run. All 120 prompts remain unexecuted. The 24 synthetic selector scenarios are prepared and structurally checked, but also unexecuted. No accuracy result for held-out v3 is available.

## Commands safe to run now

From the repository root:

```powershell
python backend/evaluation/harness/runner.py preflight
python -m unittest discover -s backend/evaluation/harness -p test_harness.py -v
```

Preflight is also the default when no mode is supplied. It checks hashes only; it does not classify prompts or call the local endpoint. Unit tests use hand-labeled toy outcomes and existing development prompts. A test verifies the development loader does not read any dataset file and another verifies that an unconfirmed run command exits before execution.

For an optional repeat development-only smoke run, choose a NEW directory:

```powershell
python backend/evaluation/harness/runner.py smoke --out backend/evaluation/development-smoke-v2
```

The smoke path contains seven fixed, already exposed development prompts. It does not read the held-out request/key content or execute the 24 selector scenarios. It exercises the real loopback /ui/route endpoint, both baselines, the policy arithmetic audit, metrics, raw recording and timing. No frontend page is changed or required. The temporary server is stopped automatically. Existing output directories are never overwritten.

## Prepared components

- baselines.py: the predeclared keyword baseline and learned-only baseline. The latter uses the frozen vectorizer/weights and thresholds directly without calling the scope guard; it does not simply reuse the full predict method.
- metrics.py: supported accuracy/coverage, accepted-task accuracy, per-task precision/recall/F1, macro-F1, clarification and false-acceptance measures, confusion counts, subtype/family results, paired baseline differences, Wilson intervals and median/nearest-rank p95. Abstentions and system errors remain in relevant denominators; undefined ratios are null.
- oracle.py: independently written Decimal arithmetic and eligibility/ranking checks for valid profiles. It does not call production selector functions. This tests agreement with the declared policy, not real model quality. A second implementation of the same specification can still share conceptual mistakes.
- selector-scenarios.json: 24 authored scenarios with explicit expected status, winner/eligible set and arithmetic explanation. Rates, fit and profile identities are fictional. Four tie cases test the comparator with explicitly equal scores; they do not prove that all such ties arise from real model profiles. The invalid-release case uses a mock and never damages active data.
- runner.py: safe preflight, development smoke and explicitly gated held-out execution. All networking is loopback, with environment proxies disabled. The runner creates its own temporary server and leaves existing local services alone.
- integrity.py and harness/manifest.json: bind harness source, tests and scenario ledger to the frozen manifest. Hashes are checked before and after a run. Changes require a new deliberate harness release before predictions, not silent updates to measured code.

## Future held-out execution — do not run yet

Only after the user requests actual evaluation:

```powershell
python backend/evaluation/harness/runner.py run --allow-heldout-v3 --out backend/evaluation/results-v3-run1
```

The explicit flag is an execution guard, not a substitute for user authorization. Without it the run command exits before loading cases. An existing results directory is rejected, including after an interrupted run; preserve it as evidence and choose a new directory for any authorized retry.

This command loads the frozen request/key snapshots, scores each case once with all three systems, then warms the local API using ten development requests and records three timing passes. Repetitions do not enlarge the scored sample size. It also runs the prepared selector suite. Startup and the first cold request are recorded separately. Timing describes local routing, not answer generation or the profiles' simulated provider latency.

## Output and interpretation

- metadata.json: run kind, hashes, runtime/platform information, startup/cold measurements and completion status. A run interrupted before completion retains running status and must not be presented as completed.
- raw.jsonl: one flushed record per scored request, including exact baseline outputs, HTTP outcome, full backend evidence, policy findings and end-to-end correctness.
- summary.json: metrics/confusion tables for each system, paired comparisons, end-to-end result and per-request policy issues.
- timing.json: warmup outcomes, three raw passes, successful round-trip latency, failed-sample counts and full-response consistency checks.
- selector-results.json: only in a held-out run; all 24 scenario outcomes with failures and raw evidence.

Transport failures, malformed results and exceptions are recorded as system errors rather than dropped or converted to correct clarification. A decision can have a correct classification while failing policy or end-to-end checks; report these separately. Completion means collection finished, not that every result passed. Inspect raw issues and all scenario failures before making a performance claim. This preparation does not write a final failure-analysis narrative because there are no held-out results to analyze yet.

The accepted labels were reviewed by one assistant who also helped draft them. Do not claim independent human validation, real-user representativeness, unfamiliar-intent generalization, real provider quality, actual billing savings or generated-answer quality. Keep the fixed family strata and sample limitations in the eventual report.

## Verification performed during preparation

11 focused harness tests passed. The seven-case development HTTP smoke completed with zero transport/system errors and zero policy-audit issues. All 21 repeated development responses matched their initial decision records. These are harness checks, not held-out results. The successful smoke artifacts are in development-smoke-v1; their metadata explicitly says development-smoke-only.

Frozen copies and original protected files verified unchanged before and after the smoke run. No provider service, paid dependency, new account, hosted deployment or frontend edit was introduced. Steps 4–5 remain deferred.
