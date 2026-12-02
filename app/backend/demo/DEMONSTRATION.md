# ZeroPrompt local demonstration — Step 2E

## What this demonstrates

Say: “At midterm, ZeroPrompt showed the interaction and routing concept. Now the existing interface sends requests to a local hybrid router: a learned English task classifier, scope checks, hard constraints and deterministic model selection. The route is computed; the answer beneath it is still a prepared sample. Profiles and estimates are illustrative, not measured provider performance.”

The supported tasks are writing, summarization, reasoning and coding. No provider is called. No account, hosting service, package installation, GPU or payment is needed. Use the installed Python 3.10+ runtime. This guide does not change the interface or prepare course Steps 3–5.

## Before presenting

1. Open a terminal in `Midterm - ZeroPrompt/zeroprompt-github`.
2. Run `python backend/rehearse_demo.py --report backend/demo/latest-rehearsal.json`. Require 14/14 PASS and “Frontend unchanged: True”. This starts its own temporary loopback server, checks the actual interface endpoint and stops that server automatically. It does not touch an already running preview or browser chats. The optional report contains only the fixed prompts in cases.json and full routing evidence.
3. Run `python backend/server.py` in the terminal and keep it running. Open http://127.0.0.1:8766. Do not use a static-only server or the published midterm site for the live routing demo.
4. Use the existing “Skip to plans” and “Continue with free tier for now” controls. These are local previews, not subscriptions.
5. Use a fresh browser session if you want a clean demonstration. Keep optional “Save chats on this device” off. Do not clear anyone's existing chats merely to rehearse.
6. Keep this guide and the local evidence report available as a terminal fallback. Existing external fonts may fall back when disconnected; routing and bundled assets work locally without external services.

Stop the presentation server with Ctrl+C when finished. If port 8766 is occupied, use `python backend/server.py --port 8767` and open that port instead.

## Reset between cases

Each case below starts independently: choose Auto; enable all twelve entries in Model library; Settings → Provider preference → All providers; Advanced → Best quality; budget $0.050. Use New conversation when helpful. New conversation alone does not reset settings. The original demo-prompt buttons reset controls, so do not click them after configuring a constraint case. Paste the exact prompt instead.

For budget $0.001, move the existing budget slider to its minimum; keyboard Home on the focused slider also reaches the minimum. For manual cases, use the existing Auto/model picker. For allowed-model cases, use the existing Model library checkboxes. These instructions add no controls.

## Suggested 6–8 minute presentation

| Time | Action | Explain |
| --- | --- | --- |
| 0:00–0:45 | Give the opening statement above. | Distinguish working routing from prepared answers and illustrative profiles. |
| 0:45–2:15 | Run writing, summary, reasoning and coding below. Open Explain the route on writing. | Four task categories; estimates, alternatives and the backend decision rule. The answer is not generated for the submitted prompt. |
| 2:15–3:15 | Repeat writing with economy, then with the minimum budget. | Priority changes ranking; a hard budget excludes candidates before ranking. |
| 3:15–4:15 | Run manual, then manual-blocked. | An eligible manual choice is honored; a blocked choice is never silently substituted. |
| 4:15–5:00 | Run no-match. | With only Opus enabled and the minimum budget, no candidate survives; input remains available to edit. |
| 5:00–6:15 | Reset controls; run vague, unsupported and multiple-tasks. | The system asks for clarification before selecting a model. It does not pretend to execute unsupported work. |
| 6:15–7:00 | Show the local rehearsal summary. | Reproducible development evidence; these rehearsed cases are not held-out evaluation or an accuracy claim. |

Keep origin and enabled-models as reserve examples if time allows. Provider origin is an illustrative label, not a claim about where data is processed.

## Exact cases and expected outcomes

All unspecified settings use the reset values above. Winners below are tied to illustrative-profiles-v2 and illustrative-selection-v1; changing profiles requires reviewing the expectations deliberately.

### writing

Reset defaults.

```text
Draft a friendly email inviting classmates to a study session.
```

Expected: **Claude Opus 5.5**. Backend status: `selected`. Task: `writing`. Open Explain the route to inspect the decision. The response remains a labeled prepared sample.

### summary

Reset defaults.

```text
Summarize the following article in three bullets. SOURCE: The team postponed delivery until Wednesday.
```

Expected: **Claude Opus 5.5**. Backend status: `selected`. Task: `summarization`. Open Explain the route to inspect the decision. The response remains a labeled prepared sample.

### reasoning

Reset defaults.

```text
Calculate the total cost of twelve tickets at 35 baht each.
```

Expected: **GPT-6 Astra**. Backend status: `selected`. Task: `reasoning`. Open Explain the route to inspect the decision. The response remains a labeled prepared sample.

### coding

Reset defaults.

```text
Write a Python function that checks whether a number is prime.
```

Expected: **DeepSeek V4.1 Flash**. Backend status: `selected`. Task: `coding`. Open Explain the route to inspect the decision. The response remains a labeled prepared sample.

### economy

Advanced → Lower cost.

```text
Draft a friendly email inviting classmates to a study session.
```

Expected: **DeepSeek V4.1 Flash**. Backend status: `selected`. Task: `writing`. Open Explain the route to inspect the decision. The response remains a labeled prepared sample.

### budget

Advanced → budget $0.001; keep Best quality.

```text
Draft a friendly email inviting classmates to a study session.
```

Expected: **DeepSeek V4.1 Flash**. Backend status: `selected`. Task: `writing`. Open Explain the route to inspect the decision. The response remains a labeled prepared sample.

### origin

Settings → Provider preference → Chinese providers.

```text
Draft a friendly email inviting classmates to a study session.
```

Expected: **MiMo-V2.6-Pro**. Backend status: `selected`. Task: `writing`. Open Explain the route to inspect the decision. The response remains a labeled prepared sample.

### enabled-models

Model library → enable only DeepSeek V4.1 Flash and MiMo-V2.6-Pro.

```text
Draft a friendly email inviting classmates to a study session.
```

Expected: **MiMo-V2.6-Pro**. Backend status: `selected`. Task: `writing`. Open Explain the route to inspect the decision. The response remains a labeled prepared sample.

### manual

Model picker → MiMo-V2.6-Pro.

```text
Draft a friendly email inviting classmates to a study session.
```

Expected: **MiMo-V2.6-Pro**. Backend status: `selected`. Task: `writing`. Open Explain the route to inspect the decision. The response remains a labeled prepared sample.

### manual-blocked

Model picker → Claude Opus 5.5; Advanced → budget $0.001.

```text
Draft a friendly email inviting classmates to a study session.
```

Expected: **manual_selection_blocked**. Backend status: `manual_selection_blocked`. Task: `writing`. The existing error area shows guidance; no answer is appended and the prompt stays in the composer.

### no-match

Choose Auto; Model library → enable only Claude Opus 5.5; budget $0.001.

```text
Draft a friendly email inviting classmates to a study session.
```

Expected: **no_match**. Backend status: `no_match`. Task: `writing`. The existing error area shows guidance; no answer is appended and the prompt stays in the composer.

### vague

Reset defaults.

```text
Do it
```

Expected: **needs_clarification**. Backend status: `needs_clarification`. Reason code: `missing_intent` (recorded in the evidence file). The existing error area shows guidance; no answer is appended and the prompt stays in the composer.

### unsupported

Reset defaults.

```text
Generate an image of a lighthouse.
```

Expected: **needs_clarification**. Backend status: `needs_clarification`. Reason code: `unsupported_request` (recorded in the evidence file). The existing error area shows guidance; no answer is appended and the prompt stays in the composer.

### multiple-tasks

Reset defaults.

```text
Write a poem and write a Python function.
```

Expected: **needs_clarification**. Backend status: `needs_clarification`. Reason code: `multiple_tasks` (recorded in the evidence file). The existing error area shows guidance; no answer is appended and the prompt stays in the composer.

## Evidence and recovery

- `cases.json` holds fixed requests and explicit expected outcomes. The runner does not derive expectations from its own current answers.
- `latest-rehearsal.json` records the actual response, classifier decision, profile checksum, candidate exclusions, ranking and explanations for each case. It also records frontend hashes and whether the run left every frontend file unchanged. Rerun the command to refresh this local artifact.
- The budget case selects DeepSeek because more costly candidates are excluded. Even at Best quality, coding can select DeepSeek: the policy combines fit, affordability and speed; it does not simply choose the largest fit number.
- A manual choice has no automatic ranking. A blocked manual choice and no-match do not offer a substitute. For failure details, use the evidence file; the preserved interface displays a concise explanation.
- A vague or multiple-task request can be repaired by replacing it with one explicit task, such as the writing case. For an unsupported image request, explain that image generation is outside this prototype, then demonstrate a supported text task.
- If the browser reports that the router is unavailable, check that the Python server is running and the browser uses its localhost port. Do not switch to the published static site and claim it is a live backend demonstration.
- If a rehearsed result changes, stop and inspect the reported failure, settings and profile version. Do not silently edit expected outcomes to make the check pass.
- If the UI cannot be shown, run the rehearsal command in the terminal and show the JSON evidence. This demonstrates the backend endpoint only; say explicitly that the interface portion could not be demonstrated.

The original How it works page, plan previews, benchmark table and image-related copy are preserved midterm content. They are not updated specifications or evidence of implemented image generation, current products, measured benchmarks or paid services. Use the opening statement and this guide to state the actual four-task scope without altering the UI.

## Completion boundary

Step 2E prepares a repeatable local demonstration. Course Step 2 now has an integrated routing proof of concept and a rehearsed demonstration package. This is not a guarantee of instructor acceptance; the implemented AI mechanism is the learned task classifier plus the hybrid routing pipeline. Course Steps 3–5 remain deferred until requested. Keep any future held-out evaluation data separate from these rehearsed prompts.
