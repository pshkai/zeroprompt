# Candidate 0.4: Step 3.5 validation

Fresh 64-case development validation completed without tuning or integration. **The candidate failed its predeclared screen.** See [the report](run1/REPORT.md).

The guard caught 5/32 challenges and blocked 0/32 supported requests. Final correctness was 51/64 versus 50/64 for the original runtime. Classifier uncertainty accounts for much of the final clarification success; explicit guard coverage remains narrow.

Cases and expectations were locked before inference after a disclosed single editorial review and lexical overlap checks. This batch is now observed development evidence, not an untouched final evaluation set. All earlier evidence, frozen v3, original runtime and UI remain unchanged. The runner refuses to overwrite run1. Everything runs locally with the Python standard library.
