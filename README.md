<div align="center">
<img src="docs/brand/zeroprompt-mark.svg" alt="ZeroPrompt logo" width="96" />
<h1>ZeroPrompt</h1>
<p><strong>A little less effort. A lot more possibility.</strong></p>
<p>One request. A selected model. An explained answer.</p>
<p><a href="https://pshkai.github.io/zeroprompt/">Interface preview</a> · <a href="https://pshkai.github.io/zeroprompt/recorded-demo.html">Recorded answers</a> · <a href="submission/ZeroPrompt_Final_Report.pdf">Project report</a></p>
</div>

## About ZeroPrompt

ZeroPrompt is an AI routing project by K³. It brings a multi-provider model library into one conversational interface, using a locally trained intent classifier and explicit constraints to select a model and explain the decision.

**Exam release 1.3** is the single current implementation. It returns generated answers through OpenAI or an explicitly selected OpenRouter model. There is no prepared-answer bank. The public Pages site shows the same interface without a hosted generation backend; recorded answers are labeled saved evidence.

## What it does

| Capability | Implementation |
| --- | --- |
| Understand task intent | TF–IDF and logistic regression trained on 288 English examples across four task families |
| Respect preferences | Enabled models, provider channel, developer origin, context and request budget |
| Choose a model | Authored task preferences, reserved cost and deterministic tie-breaking |
| Return an answer | Direct OpenAI execution for GPT models; explicit model IDs through OpenRouter for the remaining slots |
| Explain the route | Actual model identity, selection reason, usage and disclosed general fallback |
| Control spending | Persistent application caps: OpenAI $2; OpenRouter $1; no silent retry or substitution |

## Model library

The 12 mapped slots include GPT-5.4, GPT-5.4 mini, Claude Opus 5.5, Claude Fable 5, Gemini 4 Argon, Qwen3.8 Flash, Kimi K3, Muse Wonder, DeepSeek V4.1 Flash, Grok 4.7, GLM 5.3 and MiMo-V2.6-Pro. Provider access, availability and the selected budget determine eligibility. Model ranking is authored policy, not a learned or independently measured quality guarantee.

All 12 mapped models returned answers in the current live evaluation. Fable used an explicitly predeclared $0.10 request budget; the normal $0.05 budget can still correctly block it. Provider access and availability can change.

## Current evaluation

| Check | Result | Meaning |
| --- | --- | --- |
| Intent/general decisions | 28/28 (100%) | Focused authored sample: four cases per supported task and 12 challenges; keyword baseline 14/28 (50.0%) |
| Live workflows | 35/36 expected outcomes | 28 regression requests plus eight new checks |
| Strict answer assertions | 30/32 | Narrow facts, arithmetic, JSON, code and wording checks; 31 answers were generated; one provider call failed |
| Expected constraint/error cases | 4/4 | Zero budget, disabled models, conflicting manual preference and invalid output limit |

All 28 focused intent cases passed, compared with 14/28 for the keyword baseline. The sample was authored and editorially reviewed, with no exact matches against training, 160 known development requests or unit-test strings. This is not universal or independent accuracy. Both targeted failures pass: missing-options routing and exclusion of superseded summary facts. All six new source-summary checks pass. One provider HTTP 429 and one clarification preamble remain failures in the live results. [Read the protocol and full results](evaluation/RESULTS.md).

The classifier uses operation-focused learned features and unchanged confidence thresholds. A narrowly scoped formatter removes a single enclosing code fence only when raw code was requested, retaining the original provider output. Evaluation checks normalize Unicode apostrophes and enforce JSON value types. The current changes add missing-options phrase handling and source-summary instructions that distinguish final state from change history. They preserve the interface and spending caps.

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
