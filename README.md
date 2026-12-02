<div align="center">
<img src="docs/brand/zeroprompt-mark.svg" alt="ZeroPrompt logo" width="96" />
<h1>ZeroPrompt</h1>
<p><strong>A little less effort. A lot more possibility.</strong></p>
<p>One request. A selected model. An explained answer.</p>
<p><a href="https://pshkai.github.io/zeroprompt/">Interface preview</a> · <a href="https://pshkai.github.io/zeroprompt/recorded-demo.html">Recorded answers</a> · <a href="submission/ZeroPrompt_Final_Report.pdf">Project report</a></p>
</div>

## About ZeroPrompt

ZeroPrompt is an AI routing project by K³. It brings a multi-provider model library into one conversational interface, using a locally trained intent classifier and explicit constraints to select a model and explain the decision.

**Exam release 1.0** is the single current implementation. It returns generated answers through OpenAI or an explicitly selected OpenRouter model. There is no prepared-answer bank. The public Pages site shows the same interface without a hosted generation backend; recorded answers are labeled saved evidence.

## What it does

| Capability | Implementation |
| --- | --- |
| Understand task intent | TF–IDF and logistic regression trained on 192 English examples across four task families |
| Respect preferences | Enabled models, provider channel, developer origin, context and request budget |
| Choose a model | Authored task preferences, reserved cost and deterministic tie-breaking |
| Return an answer | Direct OpenAI execution for GPT models; explicit model IDs through OpenRouter for the remaining slots |
| Explain the route | Actual model identity, selection reason, usage and disclosed general fallback |
| Control spending | Persistent application caps: OpenAI $2; OpenRouter $1; no silent retry or substitution |

## Model library

The 12 mapped slots include GPT-5.4, GPT-5.4 mini, Claude Opus 5.5, Claude Fable 5, Gemini 4 Argon, Qwen3.8 Flash, Kimi K3, Muse Wonder, DeepSeek V4.1 Flash, Grok 4.7, GLM 5.3 and MiMo-V2.6-Pro. Provider access, availability and the selected budget determine eligibility. Model ranking is authored policy, not a learned or independently measured quality guarantee.

The current live evaluation attempted all 12 slots. Eleven returned answers; Fable was blocked because its reserved cost exceeded the request budget. No claim is made that every model is always available or affordable under every setting.

## Current evaluation

| Check | Result | Meaning |
| --- | --- | --- |
| Intent/general decisions | 28/40 (70%) | Four supported task categories plus general handling; keyword baseline 22/40 (55%) |
| Live workflows | 23/24 expected outcomes | One attempted run of manual selection, Auto routing, challenges and constraints |
| Strict answer assertions | 16/20 | Narrow facts, arithmetic, JSON, code and wording checks; 19 answers were generated |
| Expected constraint/error cases | 4/4 | Zero budget, disabled models, conflicting manual preference and invalid output limit |

The sample is authored and received one editorial review. Ten supported intent requests fell back. The strict live checks include two false negatives caused by curly apostrophes, one code-format failure and one budget-blocked answer. All remain in the reported denominator. These figures do not establish universal accuracy, optimal model selection or spending savings. [Read the protocol and full results](evaluation/RESULTS.md).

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
