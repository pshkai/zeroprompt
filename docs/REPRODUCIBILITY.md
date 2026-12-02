# Reproducibility

The following instructions are for reviewing or running the connected release.

```text
ZEROPROMPT CONNECTED RELEASE 2.1
KÃ‚Â³ / Kai, Kass and Kylie / 2 December 2026

START WITHOUT A KEY OR PAYMENT
1. Extract the ZIP fully. Open a terminal in ZeroPrompt_Reproducible.
2. Check Python: python --version (3.10 or later). On macOS/Linux use python3.
3. Run: python verify_package.py
   Verifies hashes, replays saved metrics and runs mocked application/harness
   tests. It never calls providers or reruns held-out inference. One test trains a temporary
   comparison model with a 1e-12 float tolerance; the saved model is not replaced.
4. Open Recorded_Demo.html in a browser to inspect saved real answers and routes.
   This file is a recording, not an interactive LLM or a live network test.
5. Optional offline routing computation: python offline_demo.py
   Uses the historical illustrative selector; no API or generated answer.

RUN THE LIVE INTERFACE
1. Configure your own key, hidden terminal input:
   python configure_api.py          (OpenAI, GPT models)
   python configure_openrouter.py   (OpenRouter, other models)
   Either provider alone works; both enable all mapped model slots when available.
2. Run: python launch_local.py --port 8771
3. Open http://127.0.0.1:8771 . Use a new conversation, select Auto, type a prompt.
4. Open the route explanation to see actual model, decision, usage and remaining
   provider budget. A listed model may later be unavailable or lack credits.
5. Stop the server with Ctrl+C. If port 8771 is busy, choose another unused port
   and open that same port. Do not stop an unrelated application.

REQUIREMENTS AND PRIVACY
Runtime: Python standard library plus a modern browser. No pip install, GPU,
LLM download, paid hosting or Docker is required. Node.js is optional for the
extra frontend check: node app/backend/tests/frontend.test.cjs
Live generation needs internet and provider credits. The classifier runs locally;
prompt/history go to OpenAI or OpenRouter and its selected model-serving provider.
No browsing, image generation or outside actions. Generated answers are unverified.

KEYS AND LIMITS
Keys are written to the current user's home folder, not the project:
  .zeroprompt/credentials.json             OpenAI
  .zeroprompt/openrouter_credentials.json  OpenRouter
Each file uses {"api_key": "your own key"}. Environment variables OPENAI_API_KEY
and OPENROUTER_API_KEY take precedence. Never include real keys in the submission.
Persistent total usage caps: OpenAI $2; OpenRouter $1. Each has a separate SQLite
ledger in .zeroprompt. Restarts/key replacement do not reset it. Uncertain failed
calls retain reservations; never delete the ledger to reset the allowance.
Set the OpenRouter key's provider-side limit to $1 with no reset as well.
Local accounting is conservative, not an account-wide guarantee. Other programs,
credit-purchase fees, currency conversion and taxes are outside these usage caps.

OPTIONAL PAID CHECKS
Only after configuring keys and accepting live usage:
python evaluate_connected.py --live --output-tokens 1024 --output verification/my-run
The output folder must be new. This runs 20 development cases, including 16
generation requests. It is NOT required for offline verification. Each request
is subject to the provider ledger and a $0.10 conservative request limit.
The UI uses a maximum $0.100 request slider and a $0.001 minimum.

EVIDENCE MAP
app/backend/model.json and data/training.json: fixed learned classifier/examples.
app/backend/connected_runtime.py: current deterministic ranking and spending logic.
app/backend/openrouter_profiles.json: explicit IDs, rates and parameter settings.
app/backend/evaluation/frozen-v3/: preserved original snapshot and hashes.
app/backend/evaluation/results-v3-run1/: 120-case historical results, 24 scenarios.
app/backend/candidates/: isolated, unintegrated development experiments.
verification/connected-release-run1/: initial connected check, 14/20 workflow pass.
verification/connected-release-run2/: same cases after adapter fix, 20/20 pass.
Both runs are development evidence; the second is a regression, not held-out data.
Older app-level README/demo documents describe historical stages. This root guide
and the final report describe the submitted connected release.

PROVENANCE
Training/evaluation examples are AI-assisted authored data, not an external
benchmark. Labels have disclosed editorial review, not independent agreement.
External pretrained provider models generate current answers; synthetic examples
train the local intent classifier. AI assistance supported code, tests and writing.
Original logo licenses remain in app/dist/assets/logos. External fonts may load.
Source claims and failed experiments are retained; no claim of universal routing
accuracy, production safety, model superiority or measured savings is made.

```
