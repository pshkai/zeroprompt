# Fresh validation of extractor 0.6

Completed one locked 96-case standalone development run. **The extractor failed its predeclared screen.** Read [the report](run1/REPORT.md).

Correct scope actions: 37/96. Supported proceed: 26/48. Challenges clarified: 11/48. Unresolved: 57/96. Two multi-output requests incorrectly proceeded. All challenge-family recall gates and the no-new-supported-blocks gate failed; execution errors were zero.

The report distinguishes guard behavior from full-router behavior and documents one invalid secondary relation probe. Original locked labels and raw results are retained, alongside a transparent sensitivity analysis. No training, tuning, integration, UI changes or frozen v3 rerun occurred.

Evidence: cases.json, LABEL-REVIEW.md, overlap-audit.json, preflight-revisions.json, protocol.json, run1/raw.jsonl, run1/summary.json, run1/failures.json and run1/annotation-issue.json. The runner refuses to overwrite run1. This batch is now observed development evidence and must not be presented as fresh after subsequent tuning.
