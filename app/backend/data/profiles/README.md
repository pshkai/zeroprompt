# Illustrative profile release v1

Prepared November 28, 2026 for Step 2B. Policy: illustrative-selection-v1.

These are fictional backend identities, not real providers or additions to the existing UI. No candidate has a claimed national origin. Prices, context capacities, task fit and modeled times are authored assumptions. No benchmarking, provider call or payment occurred.

## Contents

- illustrative-profiles-v1.json: versioned source snapshot.
- manifest.json: current version, policy version and raw-byte SHA-256.
- ../demo_registry.json: active copy, required to match the snapshot exactly.
- ../../profile_registry.py: strict decimal JSON loader and standalone validator.

The snapshot and active copy are currently byte-identical. Backend Git attributes prevent checkout line-ending conversion for these checksummed files.

## Profile values

| Fixture | Writing | Summarization | Reasoning | Coding | Input/output USD per million tokens | Context tokens | Modeled seconds |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| fixture-text | 75 | 78 | Unsupported | Unsupported | 0.20 / 0.80 | 4,000 | 3 |
| fixture-general | 95 | 90 | 80 | 80 | 1.00 / 3.00 | 16,000 | 5 |
| fixture-technical | Unsupported | Unsupported | 95 | 94 | 2.00 / 6.00 | 8,000 | 8 |

Unsupported tasks have no task-fit key; they are not represented by zero. Valid fit scores can range from 0 through 100 for supported tasks. Rates and capacity are retained from the original development fixtures. Fit and latency values come directly from the defined selection policy.

Every profile records its version and illustrative provenance (kind, date, source, note). The registry also records schema version, policy version and the provenance of the set.

## Validate locally

From the repository root:

```powershell
python backend/profile_registry.py
python -m unittest discover -s backend/tests -v
```

The loader parses decimal rates directly into Decimal, rejects duplicate JSON keys and non-finite JSON constants, and does not call external services.

The validator checks version consistency, unique IDs, provider IDs, supported-task lists, exact task-fit coverage, integer score bounds, nonnegative finite numeric rates, positive integer context capacity, positive finite latency, origin labels, provenance and calendar dates. Booleans are not accepted as numeric scores, costs or capacities. Missing values are reported, never invented.

Reports distinguish registry-level errors from individual profile errors and list usable model IDs. Duplicate IDs invalidate every occurrence. A registry-level error prevents the set from being used. The standalone release check additionally verifies the active copy, snapshot, manifest version and checksum.

## Versioning

Treat a published version as immutable by project convention. For a later change:

1. Create a new snapshot with a new profile version.
2. Update registry and per-model versions and document changed assumptions.
3. Validate the new set and copy that exact file to the active registry.
4. Update the current manifest to the new version and checksum.
5. Retain old snapshots so recorded routing decisions can be reproduced.

Do not edit a v1 score and regenerate its checksum while still calling it v1. The checksum detects accidental edits; it is not a signature or protection against intentional rewriting.

## Implementation boundary

Steps 2B and 2C are complete. The selector uses these unchanged profiles with release verification, field validation, decimal costs, origin filtering, ranking, tie-breaks and explanations. Use the route command or /route API. The older /constraints endpoint remains filter-only for compatibility. No frontend, classifier, training data or scope rules were changed by selector implementation.

All 31 implementation tests passed after profile preparation; the current suite has 44 passing tests after selector implementation. These are software checks, not real-model performance evidence or the final course evaluation.

## Separate interface catalog release v2 (Step 2D)

illustrative-profiles-v2.json is the immutable snapshot of the original twelve interface catalog IDs. ../catalog_registry.json is its active copy and catalog-manifest.json records its raw-byte SHA-256. The /ui/route endpoint checks this separate release; the default /route endpoint and CLI continue using v1 unchanged.

The catalog preserves original names, providers, origin labels, rates, modeled times, context capacities and writing/reasoning/coding fits. All are unverified illustrative assumptions. Context values in the interface are thousands of tokens and are converted to tokens in the registry. Summarization fit reuses writing fit as a newly authored demonstration assumption, without measured evidence. The catalog is not a claim that named products exist or offer these capabilities or prices. It makes no real provider calls and incurs no usage charge.
