# ZeroPrompt exam release 1.3

Use the one application under `app/`. Python 3.10+ and a modern browser are required. No GPU, local model download or runtime pip packages are needed. On macOS/Linux use `python3` if needed.

## Inspect and verify without paying

1. Extract `ZeroPrompt_Reproducible.zip` completely and open a terminal inside its folder.
2. Run `python verify_package.py`. This checks package hashes when present, the evaluated backend, saved metrics and current automated tests. Tests mock API access; one test retrains a temporary comparison classifier, without replacing the saved model.
3. Open `Recorded_Demo.html`. It contains saved real responses and failures from this release, not a live chatbot.
4. Optional frontend test: `node app/backend/tests/frontend.test.cjs` (Node.js 18+).
5. Optional free classification: `python app/backend/hybrid_router.py "Write a polite note."`

## Generate new answers

1. Run `python configure_api.py` for OpenAI and/or `python configure_openrouter.py` for OpenRouter. Enter your own key only into the hidden terminal prompt.
2. Run `python launch_local.py --port 8771`.
3. Open `http://127.0.0.1:8771`. Choose Auto, start a new conversation and type a prompt.
4. Inspect the route explanation for the actual model, classification, cost and remaining budget.
5. Stop with Ctrl+C. Use another port if 8771 is already occupied.

Live generation needs internet, credits and provider access. One configured provider is enough for its models. The model library does not guarantee eligibility: Fable can require more than the default $0.05 reservation; its evaluation case explicitly used $0.10. To use a more expensive model, deliberately increase the request budget within the existing total cap. Never reset the ledgers to bypass a cap.

Credentials and spending ledgers stay in the current user's home `.zeroprompt` directory, outside the project. Application totals are OpenAI $2 and OpenRouter $1. These are not account-wide billing guarantees. No team keys are distributed.

## Evidence and reproduction

`RELEASE.json` identifies the one release. `evaluation/protocol.json` defines the 28 focused intent cases and 36 live cases before scoring; `intent.json` and `live.json` retain all outcomes. `evaluate_exam.py` is the exact original harness; `verify_saved_results.py` recomputes its summaries without API calls. The harness refuses to overwrite saved results. Use verification for marking, not a paid rerun.

The pre-run manifest captures backend code and data. Verification checks those exact bytes and the evaluation harness; the package manifest protects all shipped files. Documentation and recorded-demo pages are generated after scoring. The learned weights and thresholds are unchanged. The scope guard and generation instructions were fixed before the current evaluation, with no tuning afterward. The live suite has 28 known regression requests and eight new missing/provided-options and source-summary checks. Intent requests have no exact training/development/unit-test duplicates; related semantic families remain. Current known development regression requests pass 160/160, which is not fresh accuracy.

`/route` and `/ui/route` both call the same connected runtime. `/classify` is a free local classifier endpoint. GitHub Pages serves this frontend without the local API; it cannot generate answers by itself.

Use the report and `evaluation/RESULTS.md` for limitations. The report and slide deck describe this release only. Check the LMS for the final deadline and rehearse as a team before presenting.
