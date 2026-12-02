# Step 3 evaluation

**The frozen v3 evaluation is complete. The router and UI remain unchanged.**

Read [the results and limitations](results-v3-run1/RESULTS.md). The scored run used all 120 frozen requests and all 24 selector scenarios. Raw evidence and its checksum manifest are preserved in results-v3-run1.

- Hybrid overall correctness: 75/120 (62.5%).
- Correct supported tasks: 50/80 (62.5%); supported coverage: 53/80 (66.3%).
- Accuracy among accepted supported requests: 50/53 (94.3%). This excludes 15 incorrectly accepted challenge cases; read the full report before citing it.
- Correct challenge clarification: 25/40 (62.5%).
- Selector scenarios: 24/24 passed; no observed policy-audit issues or system errors.

[Frozen manifest](frozen-v3/manifest.json) and [harness manifest](harness/manifest.json) remain unchanged. [Results manifest](results-v3-run1/results-manifest.json) binds the recorded evidence. [RUNBOOK.md](RUNBOOK.md) describes the prepared runner; its earlier not-yet-run language is historical.

No router, threshold, training, profile or frontend changes were made in response to the results. Everything ran free and locally. The accepted labels use the disclosed single editorial review, not independent human validation. If these findings inform later tuning, use a new untouched reviewed set for another held-out claim. Steps 4–5 remain deferred.
