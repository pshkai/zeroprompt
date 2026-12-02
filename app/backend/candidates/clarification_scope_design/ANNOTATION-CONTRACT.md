# Scope annotation contract — proposal 1

For future experimental training and development only. Existing frozen evaluation and observed validation labels are immutable. This contract adds diagnostic fields; it does not relabel historical evidence or establish a new final benchmark.

For each future example store:

- id, source, provenance, author/review method, and status (draft / reviewed / adjudicated).
- family_group and paraphrase_group; related templates, paired contrasts and structural variants must stay in one partition.
- original prompt, instruction/content character spans, and a rationale for boundaries. Offsets use Python string indexing, start inclusive and end exclusive. Evidence must be an exact substring; uncertain boundaries remain marked uncertain.
- operations: evidence spans, requested action/artifact, chosen/deferred/hypothetical status, negation and capability. Allow unknown values; never invent a missing antecedent.
- relations: same-artifact support, independent outputs, alternatives and references, linked to operation IDs.
- data origin (supplied / external_live / mixed / unspecified) and context dependency (missing operation / missing parameter / resolvable / uncertain).
- expected scope action, primary reason, secondary flags, appropriate question target, and supported task family when clear.
- reviewer rationale, confidence, disputed interpretations and adjudication notes. Low-confidence cases are resolved or designated exploratory before inference, never removed after failure.

Primary reasons: clear_supported, deferred_operation_choice, missing_operation, missing_prior_operation, independent_cross_family_outputs, external_action, external_live_lookup, unsupported_media, unresolved_scope_evidence. The last is an experimental detector state, not a shortcut gold label for hard examples. Editorial uncertainty must be resolved or tracked separately.

A clear supported case needs positive operation evidence, not merely the absence of a forbidden word. A clarification case needs evidence of why the operation is unavailable, deferred, unsupported or compound. Annotate all actual requested actions; a supplied-data clause cannot hide a later external lookup. Do not infer that all quoted text is inert or that all references require clarification.

Build contrast families around semantic changes, not just renamed entities: draft versus send; provided versus fetched facts; choose an answer versus choose an operation; title uncertainty versus operation uncertainty; code plus its tests versus code plus unrelated prose; missing prior instruction versus explicit operation with missing source text; requested action versus quoted action; negated action versus a later positive action. Vary sentence structure, positions, nominal deliverables and discourse cues. Avoid training exclusively on the recent failures.

Use a disclosed single editorial review if that remains the available review method. Do not claim independent human agreement. If additional reviewers become available, preserve their independent labels before adjudication. No additional reviewer is presumed in this package.

The diagnostic ledger is a mapping from saved outcomes, not completed evidence-span annotation and not training-ready data. Authoring complete semantic annotations and training are deferred. Any use of observed data for training must be recorded explicitly; those examples can never return to an untouched validation partition.
