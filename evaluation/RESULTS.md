# Current exam release results

Release exam-1.3, evaluated 3 December 2026. One current classifier and runtime; all final outcomes retained.

## Focused intent validation

28 new authored requests: four per supported task and 12 general-handling challenges, including six missing-options paraphrases. Current router **28/28**; keyword baseline **14/28**. All **16/16 supported requests** classify correctly with zero fallbacks, and **12/12 challenges** defer to general.

These small, focused results are not universal accuracy. Exact-string checks found no matches against 288 training examples, 160 known development requests or unit-test literals. Semantic families overlap. Labels and requests are AI-assisted authored and editorially reviewed, not independently annotated. No tuning followed scoring. Learned weights and confidence thresholds were unchanged; the scope guard and generation instruction changed.

## Targeted fixes and regression evidence

All **160/160 known development requests** pass. This includes “Which option is best for me?”, now marked missing_options and deferred to general. This is regression evidence, not fresh accuracy. Full-request matching protects named options and source text from being discarded, but cannot cover every paraphrase. The classifier reads the latest message; generation also receives supplied conversation history.

The original source-summary case live-07 now answers “Dispatch is at Gate 8 at 10:50.” It does not repeat superseded values. All **six new source-summary checks** (live-31–36) pass: final facts only, an unchanged fee, an unchanged time, multiple revisions, explicitly requested old/new history, and a venue whose name contains Old. The instruction guides generation; it is not a deterministic semantic guarantee or a source-text deletion filter.

## Connected workflows

The final live suite has **35/36 expected workflows**, **31/32 generated answers**, **30/32 strict answer checks**, **4/4 expected blocks**, **4/4 Auto task labels**, and answers from all 12 model IDs. Cases 1–28 are known regression requests. Cases 29–36 are new authored missing/provided-options and corrected-source checks. Each final case was attempted once.

- Live-16: Auto coding was classified correctly, but OpenRouter returned HTTP 429. No answer, automatic retry or substitute was used. The conservative reservation remains counted.
- Live-29: the response requests the options and needs, then asks “What choices are you comparing, and what matters most to you?” A preamble precedes it, so it fails the predeclared interrogative-opening check. Functional clarification and strict format compliance are different. Score retained unchanged.

Five of six clarification format checks passed. Both supplied-history checks passed; the options case answered Cedar without asking for options again. Source/fact checks, arithmetic, typed JSON and Python AST checks remain narrow assertions. Generated code is inspected, not executed. All failures remain in their denominators.

## Spending and reproducibility

Accounted spending increased by **$0.048569208**, including **$0.000713871** reserved for the uncertain failed call. Successful-response cost totals **$0.047855337**. No ledger reset: OpenAI cap $2, accounted $0.0194645; OpenRouter cap $1, accounted $0.301249683. These caps cover this application, not account-wide fees. Fable request budget $0.10; other defaults $0.05; output limit 1,024.

The UI is unchanged. Current protocol, raw outputs, runtime/harness hashes, overlap audit and known development results are included; no older model or evaluation snapshot is distributed. Provider rate limits and output variation remain practical risks. Results do not establish optimal model choice, safety, broad answer accuracy or cost savings.
