<p align="center">
  <a href="https://pshkai.github.io/zeroprompt/"><img src="docs/brand/zeroprompt-mark.svg" alt="ZeroPrompt logo" width="96" /></a>
</p>

<h1 align="center">ZeroPrompt</h1>

<p align="center"><strong>A little less effort. A lot more possibility.</strong><br />Describe what you need. ZeroPrompt helps choose a model to answer.</p>

<p align="center">
  <a href="https://pshkai.github.io/zeroprompt/">Interface preview</a> ·
  <a href="https://pshkai.github.io/zeroprompt/recorded-demo.html">Recorded answers</a> ·
  <a href="submission/ZeroPrompt_Final_Report.pdf">Project report</a>
</p>

---

## About ZeroPrompt

**ZeroPrompt by K³** is an AI model-routing project for people who want help choosing a suitable model without comparing services for every request. It brings task recognition, model selection, spending constraints and a conversation interface into one workflow.

The connected version accepts free-form text and returns an answer from the selected external model, together with its identity and the reason for the choice. ZeroPrompt learns to recognize task intent; it does not train a new foundation language model.

The project began as a midterm proposal and interface prototype for an undergraduate Artificial Intelligence course. The final implementation adds a trained classifier, a working backend, real provider connections and reproducible evaluation evidence.

## What ZeroPrompt does

| Capability | What it brings to the experience |
| --- | --- |
| **Task recognition** | A trained classifier recognizes writing, summarization, reasoning and coding. Uncertain requests use a disclosed general-text route. |
| **Automatic model selection** | Explicit rules combine task intent with availability, enabled models, preferences, context and estimated cost. |
| **Real answers** | The chosen model generates a response; the connected version does not select from a fixed answer bank. |
| **Control over the choice** | Users can choose Auto or a specific model, adjust priorities and set a request budget. A blocked manual choice is not silently replaced. |
| **Visible reasoning for the route** | The interface shows the actual model, selection explanation, alternatives, token usage and conservative cost accounting. |
| **Spending boundaries** | Separate persistent testing caps cover OpenAI and OpenRouter calls made by this application. |

**Request → learned intent → constraint checks → selected model → answer and explanation**

The classifier is trained. Model ranking is an authored policy, not a learned guarantee that one model will produce the best answer.

## The interface

![ZeroPrompt interface design](docs/preview.png)

The original interface brings together conversations, a model library, manual selection, routing preferences and an explanation drawer. Model-comparison scores and subscription plans remain illustrative project concepts.

**The GitHub Pages site is the static interface preview.** It does not execute the Python backend or use private API keys. The connected application and recorded examples are included in this repository; the recorded-answer page is explicitly labeled as saved evidence.

## Connected model library

| Model provider | Connected model or family | API connection |
| --- | --- | --- |
| OpenAI | GPT-5.4, GPT-5.4 mini | OpenAI directly |
| Anthropic | Claude Opus 5.5, Claude Fable 5 | OpenRouter |
| Google | Gemini 4 Argon | OpenRouter |
| Qwen | Qwen3.8 Flash | OpenRouter |
| Moonshot AI | Kimi K3 | OpenRouter |
| Meta | Muse Wonder | OpenRouter |
| DeepSeek | DeepSeek V4.1 Flash | OpenRouter |
| xAI | Grok 4.7 | OpenRouter |
| Z.ai | GLM 5.3 | OpenRouter |
| Xiaomi | MiMo-V2.6-Pro | OpenRouter |

Each of the **12 mapped models returned an answer** during the connected release checks on 2 December 2026. Availability and provider access can change. Explicit model IDs are recorded in the [OpenRouter profiles](app/backend/openrouter_profiles.json) and [connected runtime](app/backend/connected_runtime.py); broad original catalog labels are not treated as interchangeable API identities.

## What the evidence shows

| Evidence | Result | What it measures |
| --- | --- | --- |
| Frozen v3 study | 75/120 correct decisions, or 62.5% | Task-or-clarification correctness for the earlier router, compared with keyword and learned-only baselines. |
| Historical selector scenarios | 24/24 passed | The earlier illustrative selection policy, not current model quality. |
| Connected release regression | 20/20 expected workflows; 16/16 narrow answer checks | Model dispatch, Auto routes, constraints, supplied facts, simple code, JSON and arithmetic on a small development set. |

The initial connected run passed 14/20 workflows. Six endpoint errors led to an API compatibility fix, and the same cases were rerun with a larger output allowance. Both runs are retained. Two of the four Auto requests used general fallback, so intent coverage remains a limitation.

These results do **not** establish universal routing accuracy, optimal model choice or the proposal's spending and setup-time savings. The [report](submission/ZeroPrompt_Final_Report.pdf) explains the protocols, failures, limitations and next steps.

## Project materials

- [Final report](submission/ZeroPrompt_Final_Report.pdf) and [presentation](submission/ZeroPrompt_Final_Presentation.pdf)
- [Reproducible submission package](submission/ZeroPrompt_Reproducible.zip)
- [Technical and reproducibility documentation](docs/REPRODUCIBILITY.md)
- [Recorded connected checks](verification/connected-release-run2/) and [initial failures](verification/connected-release-run1/)
- [Frozen evaluation evidence](app/backend/evaluation/results-v3-run1/)
- [Contribution statement](submission/ZeroPrompt_Contribution_Statement.pdf)

## Responsible AI

Task classification runs locally. Generating an answer sends the prompt and conversation context to OpenAI or to OpenRouter and its serving provider. API credentials are configured outside the project; they are not part of the website or submission package. Optional browser history can retain conversations on the device.

Generated answers require human review. The learned taxonomy covers four authored English task families, and the current project does not provide browsing, image generation or outside actions. Model origin is not a data-residency guarantee. Local spending caps cover this application's usage rather than account-wide billing, fees or unrelated programs.

## The team

| Member | Main responsibilities |
| --- | --- |
| **Kai** | Architecture, classifier, backend, selection logic and reproducibility. |
| **Kass** | Task definitions, labels, baselines, evaluation and responsible-AI analysis. |
| **Kylie** | Interface workflow, integration acceptance, demonstration and presentation materials. |

AI assistance supported implementation, authored examples, review, testing and documentation. Dataset provenance and review limitations are disclosed in the report. Provider marks are from [Lobe Icons](https://github.com/lobehub/lobe-icons); their attribution and license are retained with the [assets](app/dist/assets/logos/).

---

<p align="center"><strong>ZeroPrompt by K³</strong><br />An AI routing project by Kai, Kass and Kylie.</p>
