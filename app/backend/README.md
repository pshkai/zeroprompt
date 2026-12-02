# ZeroPrompt hybrid router — classifier and constraints

English development prototype for writing, summarization, reasoning and coding. This directory now includes the learned classifier, scope checks, profile validation, constraints and illustrative model selection. Step 2D connects the existing browser Send action to the local backend. HTML, CSS, assets and layout are preserved; app.js now sends constraints to the backend and displays its decisions. Nothing has been deployed.

## Cost and requirements

This phase requires only locally installed Python 3.10 or newer. It uses the standard library: no package installation, API account, paid service, network download, GPU or hosting account is needed. Training, classification and constraint checking run on your existing computer. There are no provider calls or monetary charges from this code; ordinary hardware/electricity costs still apply.

The optional local HTTP API is not a hosted public service. It binds only to 127.0.0.1 and does not persist or log request text.

## Run from the repository root

The trained model is included. To reproduce training:

```powershell
python backend/hybrid_router.py train
```

Classify a fresh request:

```powershell
python backend/hybrid_router.py classify "Draft a friendly email inviting classmates to a study session."
```

Run the full routing pipeline, including versioned profile verification, ranking and explanations:

```powershell
python backend/hybrid_router.py route backend/examples/request.json
```

The example selects fixture-general under the default quality priority. Add a top-level priority of economy or balanced to the request to inspect the trade-off. All profiles and resulting estimates are illustrative. Configuration errors return CLI exit code 2; valid outcomes such as selected, no_match and needs_clarification return exit code 0.

The earlier filter-only development command remains available:

```powershell
python backend/hybrid_router.py check backend/examples/request.json
```

Run implementation checks:

```powershell
python -m unittest discover -s backend/tests -v
```

Optional API:

```powershell
python backend/server.py --port 8766
```

- GET /health: mode and version.
- POST /classify: JSON object containing prompt.
- POST /constraints: JSON object with prompt, optional task_override, and constraints.
- POST /route: the full selector; JSON object with prompt, optional priority, optional task_override, and constraints.

Open http://127.0.0.1:8766 in your browser. This server serves the existing interface and its API together. Stop it with Ctrl+C. A static-only server cannot handle routing requests.

## How the learned component works

The 192 labeled English development requests in data/training.json have 48 examples per category. They are AI-assisted development data reviewed against data/LABELING-GUIDE.md, with team review still pending, not a representative benchmark or held-out evaluation set.

Text is lowercased and split into words and adjacent word pairs. TF-IDF weights are fitted on training data only, then normalized to unit length. A four-class multinomial logistic regression model is trained with deterministic full-batch gradient descent, softmax cross-entropy and L2 regularization. Coefficients are learned; there is no keyword-to-label lookup table.

model.json records the vocabulary, IDF values, learned weights and biases, training-data hash, algorithm settings and provisional thresholds. Training is reproducible on the same implementation.

The classifier returns four uncalibrated scores. It abstains when there is no known vocabulary, the top score is below 0.45, or the top-two gap is below 0.15. These are engineering defaults, not validated confidence thresholds. It also reports the largest feature contributions separating the top two categories; those are model-score explanations, not a chain of semantic reasoning.

An explicit SOURCE: marker separates instruction from source content for classification. The entire prompt remains included in token estimation. This convention is not robust document parsing or a security boundary.

## Constraint component

The filter checks every candidate independently:

1. Model is on the user allowlist.
2. Provider is on the optional provider allowlist.
3. Candidate supports the classified task.
4. Estimated input plus reserved output fits the context capacity.
5. Estimated cost is within the user's ceiling.

Input tokens are approximated as ceil(characters / 4) + 100. Output allowance is provided by the caller (default 500). Costs use configured input/output rates per million tokens. These estimates are not guaranteed bills; provider tokenization and actual output lengths can differ.

Empty allowlists allow no candidates. A zero budget excludes positive-cost candidates. A blocked manual choice is reported rather than silently replaced. All exclusions are returned. Low-confidence classification stops before filtering unless a valid explicit task override is provided.

## Selection implementation and remaining scope

Steps 2A, 2B, 2C and 2D are complete. [SELECTION-POLICY.md](SELECTION-POLICY.md) defines the rules, [illustrative-profiles-v1](data/profiles/README.md) supplies versioned assumptions, and selector.py implements them. The new route command and /route endpoint verify the active profile checksum and metadata on each routable request, validate profiles, enforce constraints, and then select or explain why no selection is possible.

Live answer generation, measured provider profiles and final course evaluation remain outside this increment. The old check command and /constraints endpoint remain filter-only for compatibility; use route or /route for policy-backed selection.

### Full-selector request and response

Top-level request fields: prompt, priority (quality/balanced/economy, default quality), task_override, constraints. Profile data and scores are backend-owned and cannot be supplied in request JSON. Unknown request/constraint fields are rejected.

Constraints: budget_usd (numeric USD, default 0.05), output_tokens (integer 1–32000, default 500), allowed_models (IDs), allowed_providers (provider IDs), origin_preference (all/us/china, default all), manual_model (ID or null). An omitted allowlist adds no restriction; an empty list allows nothing. Unknown model IDs are invalid input; a provider allowlist that matches no provider simply yields no eligible candidates.

The default v1 fictional profiles have no claimed origin. A restricted origin preference therefore excludes them all; no national affiliation is invented. Provider and origin restrictions are intersected.

All /route JSON decimals are parsed directly into Decimal. Cost calculation and ranking use precision 28, round-half-even, and scores quantized to nine decimal places for sorting. Ranking keys are score descending, cost ascending, fit descending, time ascending, then stable ID ascending. API decimal output fields are strings to preserve precision; classification scores remain ordinary numeric values. score is the quantized ranking value, while raw_score is the sum of weighted_contributions before quantization.

The response contains classification, effective_task, task_source, selected_model and selection. Selection includes policy/profile versions, illustrative provenance, release checksum, candidate exclusions, eligible candidate scores/contributions/ranks, normalization values, winning rule, tie-break rule and an explanation. Manual selection has no computed ranking and records user_manual_choice.

Semantic outcomes are selected, no_match, manual_selection_blocked, needs_clarification and configuration_error. /route returns HTTP 200 for the first four, HTTP 400 for malformed input, and HTTP 503 for invalid/unavailable profile configuration. No error triggers a fallback model or provider call.

Scoped-out or unresolved requests stop before profile ranking. An explicit task override can resolve uncertainty but cannot bypass unsupported/multiple-task checks. Invalid profiles are excluded with field-level details; all-invalid profiles or registry-level errors stop selection. A failed release checksum prevents use of the active registry.

### Selector verification

All 44 implementation tests passed, including policy arithmetic, decimal budget equality, zero-cost candidates, every tie-break level, registry-order independence, origin/provider intersection, blocked manual choices, invalid profiles, release-integrity failure, scope gating and HTTP round trips. Existing classifier training reproducibility still passes. Profile snapshots, training data, learned model and frontend files were not changed during selector implementation.

data/demo_registry.json contains three explicitly fictional backend fixtures. It does not replace the site's model catalog. Its capability, cost and capacity values exercise the constraint logic and are not real-provider facts. Later, verified configuration and model-suitability evidence can replace it without changing the classifier/filter boundary.

## Verification and known limits

The original 14 checks covered classifier and constraint behavior; the current suite has 48 Python implementation tests, plus frontend JavaScript checks. These are development checks, not Step 3 results or a model-accuracy estimate. They must not be reused as untouched final evaluation cases.

The small classifier does not understand arbitrary English. Its original learned-only pipeline accepted “Create a painting of a lighthouse.” as writing. The scope guard now intercepts this case before classification, but it is a bounded rule system, not a general out-of-scope detector or language detector. Similar vocabulary, negation, mixed requests and unusual phrasing may still mislead the pipeline.

The team should review labels and expand varied development requests before judging generalization. Keep future evaluation requests separate. No claims about actual provider quality, savings, setup time or real-world routing performance are established.

The November 28 data revision and its labeling decisions are documented in data/LABELING-GUIDE.md. Run `python backend/review_data.py` to audit the data and reproduce the fixed development-probe comparison. Results and remaining failures are saved in data/development_review.json. These developer-visible probes are not final course evaluation cases. Training parameters and thresholds were not changed in this data-only revision.

## Scope guard: ambiguous and unsupported requests

The subsequent scope revision adds scope_guard.py before the learned classifier. The model, 192 training requests, training settings and uncertainty thresholds are unchanged.

- Direct requests for actual media generation, bookings, selected external-app actions and live lookups return needs_clarification with reason_code unsupported_request, a capability explanation and a suggestion to rephrase as a supported text task.
- Distinct supported operations joined by common conjunctions, sentence breaks, newlines or semicolons return reason_code multiple_tasks. The caller is asked to submit one task first.
- Generic requests such as “Do it” return missing_intent. Unknown vocabulary and uncertain scores have their own reason codes and clarification messages.
- Requests for captions, textual prompts, narration scripts, prose about technical topics and code for those operations pass the scope screen and continue to the classifier. Passing the screen does not guarantee a confident classification.
- The explicit SOURCE: boundary excludes supplied content from both scope inspection and learned features.
- A task_override may resolve vague or low-confidence intent, but cannot bypass an unsupported or multiple-task decision. Such requests stop before candidate filtering even if the caller supplies an override. Rewrite the prompt to the supported task actually wanted.

The API and CLI share this behavior. No provider call, external action, frontend wiring or UI edit was added.

### Verification

All 23 implementation tests pass, including multiple paraphrases and paired supported/unsupported examples, API behavior, constraint blocking and training reproducibility. All 192 training instructions pass the scope screen.

On the existing eight developer-visible ambiguous/unsupported probes, clarification increased from 4/8 after the data revision to 8/8 with scope checks. The 24 supported probes remain at 19 accepted correct classifications, five clarification responses and zero accepted wrong labels. These cases informed development and are not independent evaluation or evidence of universal detection.

The checks inspect a small set of English operation patterns. They can miss implicit requests, unusual verbs, connectors, quotations, complex negation and instructions after unrecognized boundaries, or flag innocent wording. They do not decompose tasks, execute requests, verify provided attachments or replace final evaluation. Source separation is a formatting convention, not a security boundary. Everything runs locally using the Python standard library.

## Provenance

Implementation and initial labeled examples were prepared with AI assistance for team review. No external datasets, pretrained models or third-party runtime packages are used. Summarization now uses the existing response layout with an accurate category label and a clearly marked prepared sample. Course Steps 3–5 remain deferred.

## Step 2D: existing interface connected locally

The original Send control posts to /ui/route. Priority, budget, enabled models, origin preference and manual choice go to the backend. Classification, filtering, ranking and tie-breakers all run there. The browser uses the returned winner and explanation, with no keyword classifier, local ranking fallback or artificial response delay. Exact backend evidence is retained with the conversation route; numeric conversion is only for display.

The original catalog's twelve IDs are preserved in illustrative-profiles-v2. /ui/route verifies catalog_registry.json against that snapshot and catalog-manifest.json. /route and the CLI retain the original v1 fixtures. Names, provider/origin labels, rates, latency, capacities and task-fit scores in v2 are authored, unverified demonstration assumptions, not current provider facts. Summarization reuses each model's writing fit as an explicit illustrative assumption. No provider or model is executed.

Successful routes show the existing prepared responses. Summarization has a prepared sample in the same bubble layout; it does not summarize user text. Ambiguous, unsupported and blocked requests show guidance in the existing error area and preserve the input. The original image demo button remains, but actual image generation is outside this four-task router and requests clarification. Other subject-specific demo prompts are routed or clarified under the four supported text tasks. Existing saved conversations retain their historical route explanations.

Cancellation aborts the request and ignores stale completions. Network failure or a ten-second timeout preserves the request and resets Send. Backend errors never trigger a substitute model. Existing optional browser chat persistence remains unchanged; the server does not save prompts. Existing externally hosted fonts remain as in the midterm; routing itself needs no external service.

Verification commands from the repository root:

```powershell
python -m unittest discover -s backend/tests
node --check dist/app.js
node backend/tests/frontend.test.cjs
```

48 Python tests cover the existing router plus catalog integrity, four-task routing, controls, HTTP integration, path containment and unchanged HTML/CSS/assets. JavaScript checks cover catalog parity, decision mapping, control serialization, cancellation and network errors. Browser checks verified writing selection, the backend explanation drawer, the summarization label and unsupported-request guidance. These remain development checks, not course Step 3 evaluation.

Step 2E is prepared: see [the local demonstration guide](demo/DEMONSTRATION.md) for setup, a timed presenter script, exact prompts, control settings, expected outcomes and recovery steps. Run `python backend/rehearse_demo.py --report backend/demo/latest-rehearsal.json` for the 14-case HTTP rehearsal. It uses a temporary loopback server and leaves the interface unchanged. These rehearsed development cases are not held-out evaluation. Course Steps 3–5 remain deferred.

## Step 3 preparation

[Evaluation preparation](evaluation/README.md) provides the labeling rules, predeclared protocol and 120 candidate held-out requests with a separate proposed label key. These files have not been passed through the router. Team review and a final freeze are pending; no final evaluation score is claimed. The existing interface and runtime are unchanged.
