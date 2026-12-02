# Step 2A — Model-selection policy

Policy ID: illustrative-selection-v1  
Defined: November 28, 2026  
Status: implemented in selector.py through the local route command and /route API  
Scope: English writing, summarization, reasoning and coding  
Execution: local, no provider calls or service charges

## Purpose and claims

Choose an eligible candidate using explicit user preferences and versioned illustrative profiles. Demonstrate the routing algorithm, not which real provider is best.

The learned classifier determines task intent. Scope checks and hard constraints determine whether routing may proceed. The selector ranks the remaining candidates using the policy below. Classification scores are not model-quality scores and must never substitute for task-fit values.

The policy is implemented by Step 2C. The full route pipeline now selects a model; the earlier /constraints endpoint remains filter-only. Frontend files, classifier training and profile assumptions were not changed by selector implementation.

## Decision order

1. Validate request and policy configuration. Reject invalid priority values, unknown IDs, negative/non-finite budgets and malformed token allowances; do not silently choose a default for an invalid supplied value. Omitted priority defaults to quality, matching the existing UI.
2. Run scope checks and task classification. Unsupported/multiple-task requests require a rewritten request. Uncertain classification requires clarification or an explicit supported task override. An override cannot bypass scope restrictions.
3. Validate the configured candidate profiles. Profiles are backend-owned; do not accept scores or prices from request payloads.
4. Apply every hard constraint to every candidate and record all exclusion reasons.
5. If a manual model was requested, select exactly that model only if it passes all checks. Otherwise return manual_selection_blocked; never substitute another model.
6. In Auto mode, rank the eligible candidates using the selected priority.
7. Return the decision, full explanation and provenance. No answer generation, retry or external action follows automatically.

The priority setting never relaxes constraints, changes task classification or overrides a blocked manual choice.

## Hard constraints

| Check | Requirement |
| --- | --- |
| Profile validity | Complete, valid, explicitly illustrative profile with required fields |
| Model enablement | ID appears in the user's allowed model list; an empty list allows none |
| Provider allowlist | Provider is permitted; an explicit empty list allows none |
| Existing origin preference | If supplied, the profile origin matches us or china; all adds no origin filter |
| Supported task | Candidate explicitly supports the effective task |
| Context capacity | Estimated input tokens + reserved output tokens <= configured capacity |
| Estimated budget | Estimated request cost <= budget_usd |

Origin preference is a catalog filter, not a processing-location or privacy guarantee. If both a provider allowlist and origin preference are supplied, intersect them. Do not convert an origin into an assumed storage location.

An unknown/missing origin is excluded when a restricted origin preference is requested. Current fictional fixtures have no origin; do not invent national origins for them. They remain usable with the all setting.

An invalid candidate profile is excluded with invalid_profile and field-level details. If every configured profile is invalid, return configuration_error. If valid profiles exist but none satisfy constraints, return no_match.

No minimum fit threshold is introduced in v1. Task support is a capability gate; an illustrative fit score is only a ranking preference. Selecting a supported low-fit candidate is possible when constraints leave few options and must be visible in its explanation.

## Required illustrative profile fields

Retain the existing fixture fields: id, provider, tasks, input_usd_per_million, output_usd_per_million and context_tokens. Extend profiles in Step 2B with:

| Field | Definition |
| --- | --- |
| profile_version | Immutable version of the authored profile set |
| provenance | illustrative, with source note and date; never measured for these fixtures |
| task_fit | Integer 0–100 for every supported task; no value for unsupported tasks |
| modeled_latency_seconds | Positive finite illustrative full-response time |
| origin | Optional existing catalog label; unknown is permitted only with all origins |

IDs must be unique. Rates must be finite and nonnegative. Capacity must be a positive integer. Missing fit values must not become zero or inherit another task's score. Task fit, rates and latency are authored assumptions, not calibrated probabilities or observations.

For later integration, use profiles tied explicitly to existing catalog IDs and preserve their illustrative provenance. Do not secretly map a fictional fixture winner to a real provider name. The three fixtures below are backend demonstration identities only; they are not additions to the UI catalog.

## Cost estimate

Preserve the current backend convention:

- Input estimate I = ceil(character count / 4) + 100.
- Output reservation O = requested output_tokens, default 500.
- Context requirement = I + O.
- Estimated cost C = (I × input rate + O × output rate) / 1,000,000.

Character count means Python string length, matching the backend; it is not provider tokenization. Include the full prompt, including SOURCE content, in this estimate. There is no chat-history token accounting in this increment. Budget equality is eligible. Zero budget permits only zero-cost candidates, if any.

Use decimal arithmetic for budget comparisons and ranking, reading decimal rates without binary floating-point conversion. Round only display values; never compare a display-rounded cost to the budget.

This is an estimate under an output reservation, not a real billing guarantee. No actual tokens are consumed.

## Ranking formula

For each eligible candidate m:

- Q(m) = its illustrative fit for the effective task, 0–100.
- C(m) = its estimated request cost.
- T(m) = its illustrative latency.
- Cmin = minimum cost among eligible candidates.
- Tmin = minimum latency among eligible candidates.
- Affordability A(m) = 100 × Cmin / C(m).
- Speed S(m) = 100 × Tmin / T(m).

Zero-cost rule: if Cmin is zero, A is 100 for every zero-cost candidate and 0 for positive-cost candidates. T must always be positive, so speed never divides by zero.

Score(m) = wQ × Q(m) + wA × A(m) + wS × S(m).

| Existing UI label | Existing value | Fit weight | Affordability weight | Speed weight |
| --- | --- | ---: | ---: | ---: |
| Best quality | quality | 0.92 | 0.04 | 0.04 |
| A little of both | balanced | 0.65 | 0.23 | 0.12 |
| Lower cost | economy | 0.28 | 0.65 | 0.07 |

These weights retain the original preference weights. Cost/time normalization changes from the original fixed caps to ratios within the eligible set. This change is intentional, must be recorded in the policy version and is not yet deployed.

Best quality means quality-weighted selection, not an unconditional maximum-fit guarantee. Lower cost means cost-weighted selection, not a guarantee of choosing the absolute cheapest. Modeled time is a secondary preference already present in the original routing formula. None of these scores establishes actual output quality or speed.

Changing eligibility can change normalization and rankings. Scores are comparable only within one decision and profile/policy version; never use them as global model ratings.

## Determinism and ties

Compute with decimal arithmetic at precision 28. Quantize the combined score to nine decimal places using round-half-even for the ranking key. Sort by:

1. Score descending.
2. Estimated cost ascending, without display rounding.
3. Task fit descending.
4. Modeled latency ascending.
5. Stable model ID ascending by case-sensitive code-point order.

Do not use registry order, randomness, current time or provider origin as a tie-breaker. If only one eligible candidate exists, select it and explain that constraints left only one option.

## Proposed illustrative profiles and worked decisions

These values defined the Step 2B profile-development step. As of November 28, 2026, they are recorded in illustrative-profiles-v1, with an active copy in data/demo_registry.json and a versioned snapshot under data/profiles/. Step 2C now uses them for local selection.

| Backend fixture | Writing fit | Summary fit | Reasoning fit | Coding fit | Input/output rate per million | Context | Time |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| fixture-text | 75 | 78 | Unsupported | Unsupported | $0.20 / $0.80 | 4,000 | 3 s |
| fixture-general | 95 | 90 | 80 | 80 | $1.00 / $3.00 | 16,000 | 5 s |
| fixture-technical | Unsupported | Unsupported | 95 | 94 | $2.00 / $6.00 | 8,000 | 8 s |

The rate/capacity values are retained from the original fixtures; Step 2B added the specified task fit and modeled latency. Their purpose is to expose trade-offs, not assert provider facts.

For an assumed input estimate of 200 tokens, output reservation of 500 and $0.05 budget, costs are $0.00044, $0.00170 and $0.00340 respectively.

Writing: fixture-technical is excluded as unsupported.

| Priority | fixture-text score | fixture-general score | Selected |
| --- | ---: | ---: | --- |
| quality | 77.000000 | 90.835294 | fixture-general |
| balanced | 83.750000 | 74.902941 | fixture-text |
| economy | 93.000000 | 47.623529 | fixture-text |

Reasoning: fixture-text is excluded as unsupported.

| Priority | fixture-general score | fixture-technical score | Selected |
| --- | ---: | ---: | --- |
| quality | 81.600000 | 91.900000 | fixture-technical |
| balanced | 87.000000 | 80.750000 | fixture-general |
| economy | 94.400000 | 63.475000 | fixture-general |

Displayed scores are rounded to six places for readability; the ranking precision above governs implementation. Calculations were checked locally with decimal arithmetic.

Additional expected decisions:

- Writing budget $0.001: fixture-text is the only eligible candidate, regardless of priority.
- Writing budget $0.0001: no_match; no candidate fits.
- Manual fixture-general for writing at $0.001: manual_selection_blocked, even though fixture-text fits.
- Manual fixture-text for coding: manual_selection_blocked due to unsupported task.
- Empty allowed model list: no_match.
- “Generate an image”: needs_clarification before any model ranking.
- “Summarize this and build an app”: needs_clarification before any ranking.

## Decision output contract for Step 2C

Preserve existing classification and constraint evidence. Add a selection section containing:

- policy_version, profile_version and profile provenance.
- priority and selection mode (auto or manual).
- selected_model ID, or null.
- Effective task and task source (classifier or explicit override).
- Per-candidate eligibility and every exclusion reason.
- Per-eligible-candidate Q, C, T, A, S, weighted contributions, score and rank.
- The normalization minima, input estimate, output reservation and budget.
- Winning rule, any tie-break rule actually used and a concise explanation.

For manual selection, record that the user chose the eligible candidate. Do not claim the score selected it. Ranking is not needed for manual choice; scores may be omitted rather than presented as causal.

Explanation example: “Auto selected fixture-general for writing because it had the highest quality-weighted illustrative score among the two eligible candidates. Its fit is 95/100 and estimated cost is $0.00170, within your $0.05 limit. Profiles are illustrative; no provider was called.”

Return semantic outcomes consistently: needs_clarification, selected, no_match, manual_selection_blocked, configuration_error. Invalid user input remains an input error. These are implemented by /route; /constraints remains the older filter-only endpoint and returns eligible_candidates with selected_model null when candidates qualify.

## Existing UI and integration boundary

The current Auto/manual picker, three priority choices, budget slider and provider-origin preference already express the relevant preferences. No new control is needed or authorized here.

Later transport integration must preserve IDs and translate the slider's displayed-dollar value correctly (existing raw slider value / 1000). Summarization remains an accurate internal task label; do not falsify it as writing to hide an adapter mismatch. Current fictional IDs and the internal summarization label require an explicit adapter decision in the integration step; this policy does not silently solve that mismatch or change the UI.

The existing explanation drawer must eventually describe the actual decision using its existing presentation structure. Current frontend sample content and backend are still separate. No browser files are edited by this policy.

## Checks required when implementing

Implement the worked decisions plus: exact budget equality, zero-cost candidates, ties unaffected by registry order, a sole eligible model, all-invalid profiles, missing fit/latency, simultaneous provider and origin filters, blocked manual choices, and scope rejection before selection. Check weighted contributions sum to the reported score. Confirm identical inputs and versioned profiles produce identical decisions.

Keep these as development checks. They do not replace the later course evaluation, establish actual savings, or prove real-model performance.

## Next milestone

Steps 2A–2C are complete: defined policy, versioned profiles and locally implemented selector with validation, ranking, tie-breaks and explanations. Next is Step 2D: integrate with the existing interface without redesign, resolving the fixture/catalog identity and internal-task-label adapter requirements explicitly. Step 2E is the end-to-end demonstration. The UI remains untouched so far. Steps 3–5 remain deferred.
