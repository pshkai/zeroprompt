# Step 3.6 proposal: broader clarification scope design

Status: design and diagnostic preparation only, 2026-11-29. Step 3.5 fresh validation is complete; its screen failed. No new executable candidate, training, threshold selection, router tuning, evaluation run or integration is included in this package.

## Evidence and objective

Candidate 0.4 caught 5/32 clarification challenges: 0/16 ambiguous, 1/8 multiple-task and 4/8 unsupported. It blocked 0/32 supported requests. Final correctness of 51/64 conceals 20 challenge guard misses rescued by classifier uncertainty. Six supported requests also received unnecessary final clarification from the unchanged classifier. A stronger scope detector must identify why clarification is needed while preserving clear supported requests; it cannot fix the six downstream classifier failures by itself.

The previous perfect guard score was on observed development cases. Additional whole-sentence exceptions would risk fitting the latest batch again. The proposal is a compositional scope layer, with a separately learned local scope detector as an experimental component. This is a design hypothesis, not a claim that it will outperform candidate 0.4.

## Proposed architecture

1. Mark instruction and content regions, preserving offsets into the original prompt. Explicit source blocks, quotations, code and ordinary examples are possible content, but quotation marks alone do not prove that something is data. Identify the governing instruction. Never delete an entire sentence simply because it contains negation or a reference.
2. Represent requested operations and their relations. Record requested artifact, action, object, negation, commitment (requested / deferred / hypothetical), data origin and dependency on prior instructions. Distinguish alternative operations from multiple requested outputs; link tests/explanation to the same code artifact. These are scope facts, not replacements for the four-class task prediction.
3. Experiment with an auxiliary local scope detector trained on explicit scope labels: clear operation, deferred choice, missing operation/reference, independent cross-family outputs and unsupported capability. A word/character feature model with structural cues is a reasonable first research candidate. Keep its model, features, training data and calibration separate from the deployed four-class classifier. No model downloads or services are necessary for this proposed experiment; implementation and performance remain unverified. A deterministic compositional version should be retained as an ablation to test whether the learned component actually helps.
4. Apply an explicit decision policy to grounded evidence. The detector proposes scope facts; the policy produces proceed, clarify with a specific reason, or unresolved scope evidence. Unsupported execution is decided from what is actually requested, not topical nouns. Unresolved detector evidence must be measured separately and must not silently count as a correctly recognized challenge. If routed onward in an experiment, record that fallback and any classifier rescue.
5. For proceed, pass the original unmodified prompt to the existing task classifier and selector. For clarify, return the existing response shape with no selected model. Keep detailed evidence in experimental logs. No frontend redesign is needed or proposed. Any future integration would require a separate decision after validation.

## Scope representation and decision policy

| Dimension | Values / distinction | Why it matters |
| --- | --- | --- |
| Instruction role | actual request / quoted or source content / uncertain | A quotation about transferring funds is not necessarily a transfer request. |
| Operation commitment | chosen / explicitly deferred / absent / uncertain | Asking the system to choose an option is reasoning; the user withholding the operation is ambiguity. |
| Context dependency | operation recoverable / missing prior operation / missing parameter only | Missing titles or source text do not necessarily prevent task routing. |
| Output relation | one artifact / supporting substep / independent outputs / alternatives / uncertain | Code and its tests differ from code and an unrelated speech. |
| Data origin | supplied / external live / mixed / unspecified | Extracting a recorded value differs from fetching a live board. |
| Capability | text or code / external action / live retrieval / media output / uncertain | Capability depends on requested output and execution, not words such as account or latest alone. |

Resolve whether an operation is actually requested before capability checks. If a chosen request contains an unsupported action, unsupported takes precedence over cross-family multi-task classification. If the user explicitly defers choosing an operation, ask which operation, rather than treating all alternatives as requested. Otherwise, independent chosen outputs across task families require prioritization; a missing prior operation or absent operation requires restatement. A single clear supported operation proceeds. Same-family multiple outputs remain one task family under the existing evaluation policy. Missing execution parameters are not automatically scope ambiguity.

Overlap examples requiring editorial adjudication before any new dataset is frozen: a deferred choice that includes an unsupported option; uncertain source attribution; a comparison followed by a rewritten conclusion; pronouns referring to an operation explicitly present in the same message. Record secondary flags as well as the primary decision. Do not retroactively alter frozen v3 labels or candidate 0.4 validation labels to match this proposed policy.

## Clarification content

Use the narrowest supported question: choose between the stated operations; restate the unavailable earlier instruction; select which independent output to handle first; or supply facts / request a draft instead of external execution. Do not ask again for a task that is already clear merely because a title is missing. Do not claim external execution is available. Evaluate reason and question suitability separately from the binary action; a generic uncertainty response is not evidence of correct scope diagnosis.

## Execution plan

1. Completed now: preserve evidence, map all 64 observed outcomes, specify scope annotations and lock a future experiment protocol. This is Step 3.6 design preparation, not candidate 0.5 implementation.
2. Later implementation stage: create a separate experimental module and annotate an observed training/development corpus under the new contract. Include difficult supported counterexamples alongside every clarification family. Keep existing original code and artifacts immutable.
3. Later training stage: compare compositional rules alone with the auxiliary learned detector plus policy. Group related prompts and paraphrases before splitting data. Tune only within declared training/development partitions; record every attempted configuration. The original four-class classifier, its thresholds and selector remain fixed unless separately authorized.
4. Later validation stage: after selecting and hashing a candidate, author/review a fresh structural-family-aware batch, freeze labels and run once. Include original runtime and candidate 0.4 as baselines. Report reason recognition, false blocks, guard recall and final outcomes separately.
5. Later decision: integrate only if evidence supports it and integration is authorized. A failed screen leads to a documented diagnosis, not silent adjustment and rerunning the same validation set as fresh.

## Limits and alternatives

A structured representation still needs a parser or annotator and can fail; it is not automatically semantic understanding. A local learned scope detector needs enough reviewed diverse examples and can overfit lexical cues. No accuracy or runtime promise is made here. A large local language model is not the first experiment: it adds hardware and reproducibility demands that are unnecessary to establish this proof of concept. This choice does not rule out later comparisons. The current package uses Python standard library file processing only, with no new dependencies or paid services.
