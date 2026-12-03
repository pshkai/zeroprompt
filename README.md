<div align="center">
<img src="docs/brand/zeroprompt-mark.svg" alt="ZeroPrompt logo" width="96" />
<h1>ZeroPrompt</h1>
<p><strong>A little less effort. A lot more possibility.</strong></p>
<p>One request. A selected model. An explained answer.</p>
<p><a href="https://pshkai.github.io/zeroprompt/">Interface preview</a> · <a href="https://pshkai.github.io/zeroprompt/recorded-demo.html">Recorded answers</a> · <a href="submission/ZeroPrompt_Final_Report.pdf">Project report</a></p>
</div>

## About ZeroPrompt

ZeroPrompt is an AI routing project by K³. It brings a multi-provider model library into one conversational interface, using a locally trained intent classifier and explicit constraints to select a model and explain the decision.

**Exam release 1.4** is the single current implementation. It returns generated answers through OpenAI or an explicitly selected OpenRouter model. There is no prepared-answer bank. The public Pages site shows the same interface without a hosted generation backend; recorded answers are labeled saved evidence.

## What it does

| Capability | Implementation |
| --- | --- |
| Understand task intent | TF–IDF and logistic regression trained on 288 English examples across four task families |
| Respect preferences | Enabled models, provider channel, developer origin, context and request budget |
| Choose a model | Authored task preferences, reserved cost and deterministic tie-breaking |
| Return an answer | Direct OpenAI execution for GPT models; explicit model IDs through OpenRouter for the remaining slots |
| Explain the route | Actual model identity, selection reason, usage and disclosed general fallback |
| Control spending | Persistent application caps: OpenAI $2; OpenRouter $1; one budget-checked same-model retry for eligible rate limits |

## Model library

The 12 mapped slots include GPT-5.4, GPT-5.4 mini, Claude Opus 5.5, Claude Fable 5, Gemini 4 Argon, Qwen3.8 Flash, Kimi K3, Muse Wonder, DeepSeek V4.1 Flash, Grok 4.7, GLM 5.3 and MiMo-V2.6-Pro. Provider access, availability and the selected budget determine eligibility. Model ranking is authored policy, not a learned or independently measured quality guarantee.

All 12 mapped models returned answers in the current live evaluation. Fable used an explicitly predeclared $0.10 request budget; the normal $0.05 budget can still correctly block it. Provider access and availability can change.

## Current evaluation

| Check | Result | Meaning |
| --- | --- | --- |
| Intent/general decisions | 28/28 (100%) | Known regression set: four cases per supported task and 12 challenges; keyword baseline 14/28 (50.0%) |
| Live workflows | 25/25 recorded outcomes | Provider calls with current formatting replayed locally |
| Strict answer assertions | 22/23 | Narrow facts, arithmetic, JSON, code and wording checks; 23 real answers; one valid clarification fails the cue-word checker |
| Expected constraint/error cases | 4/4 | Zero budget, disabled models, conflicting manual preference and invalid output limit |

The current intent regression set scores 28/28 versus keyword 14/28; this is not fresh or universal accuracy. Eight separately disclosed fault-injection tests verify bounded rate-limit handling and conservative formatting without API calls. The final provider run returned 23 answers across all 12 models; current formatting was then replayed on those saved answers after one acknowledgement update. Raw text and raw/final checks remain inspectable. Seven clarification outputs meet question-form requirements; one useful question still fails a narrow cue-word check, retained in the 22/23 score. [Read the protocol and full results](evaluation/RESULTS.md).

The classifier uses operation-focused learned features and unchanged confidence thresholds. A narrowly scoped formatter removes a single enclosing code fence only when raw code was requested, retaining the original provider output. Evaluation checks normalize Unicode apostrophes and enforce JSON value types. The current changes add one bounded retry for a transient HTTP 429 and grammar-only clarification cleanup. Retries preserve the selected model, respect both budgets, retain uncertain reservations and record every attempt. Quota errors and long delays stop safely. They preserve the interface and spending caps.

## Project materials

- [Five-page final report](submission/ZeroPrompt_Final_Report.pdf)
- [Presentation](submission/ZeroPrompt_Final_Presentation.pdf)
- [Contribution statement](submission/ZeroPrompt_Contribution_Statement.pdf)
- [Reproducible application package](submission/ZeroPrompt_Reproducible.zip)
- [Technical setup and reproducibility](docs/REPRODUCIBILITY.md)
- [Current raw evaluation records](evaluation/)

## Responsible AI

Prompts and history leave the computer for generation. Keys are stored outside the project. Answers are unverified and need human review; browsing, image generation and outside actions are unavailable. UI comparison figures are illustrative, not benchmark results. English authored examples limit generalization. The proposed cost and setup-time savings remain unmeasured.

## Team

| Member | Contribution |
| --- | --- |
| Kai | Architecture, classifier, routing, backend and reproducibility |
| Kass | Labels, review, baseline, evaluation and responsible AI |
| Kylie | Interface, demonstration, report and presentation |

Developer: [Kai on GitHub](https://github.com/pshkai) · [LinkedIn](https://www.linkedin.com/in/pshkai) · [Email](mailto:pshkai.business@gmail.com)

AI assistance supported implementation, authored data, review, testing and writing. External pretrained models generate answers. Third-party logo attribution is retained in [asset sources](app/dist/assets/logos/SOURCES.md).

<div align="center">ZeroPrompt by K³</div>
