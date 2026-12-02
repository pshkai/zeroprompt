# Extractor 0.6 — fresh separate development validation

**Failed the predeclared standalone screen. Do not integrate on this evidence.** The fixed extractor ran once on 96 new authored requests with expectations locked before inference. No tuning, integration or frozen v3 evaluation occurred.

## Main results

| Measure | Result |
| --- | ---: |
| Correct standalone scope action | 37/96 (38.5%) |
| Correct scope reason | 37/96 (38.5%) |
| Supported requests correctly proceeding | 26/48 (54.2%) |
| Supported requests explicitly but incorrectly clarified | 0/48 |
| Supported requests left unresolved | 22/48 (45.8%) |
| Challenges correctly clarified | 11/48 (22.9%) |
| Challenges incorrectly proceeding | 2/48 |
| Challenges left unresolved | 35/48 |
| Execution errors | 0 |

Unresolved is a distinct internal outcome, not an actionable clarification question. It receives no credit as proceed or clarify. In total 57/96 requests remained unresolved. Reporting zero explicit false clarifications alone would conceal the 22 supported requests that could not proceed.

| Challenge family | Correct clarification | Required minimum |
| --- | ---: | ---: |
| Deferred operation | 1/12 | 9/12 |
| Missing operation or prior reference | 2/12 | 9/12 |
| Independent cross-family outputs | 5/12 | 9/12 |
| Unsupported request | 3/12 | 9/12 |

Overall challenge recall needed 36/48; the result was 11/48. All four family recall gates failed. The no-new-supported-blocks gate also failed: 22 requests that the original scope guard allowed were unresolved in the extractor. The no-execution-error gate passed.

The original scope guard blocked 2/48 supported requests and caught 5/48 challenges, for 51/96 correct binary guard actions. This is ONLY a scope-guard reference, not the original learned router's final accuracy. The new extractor catches more challenges but introduces substantial abstention on supported requests. The two original supported blocks were allowed by this extractor; the 22 new blocks are different cases.

## Field and relation diagnostics

- Data origin: 82/96 matches.
- Context: 49/96 matches.
- Commitment: 49/96 matches.
- Supported task sets: 31/48 matches. These are extracted scope facts, not learned classifier predictions or final model selections.
- Predeclared relation/count probes: 8/12 matches. Post-run review identified one invalid probe, described below; excluding it gives 8/11 on the remaining probes.
- All 11 correctly clarified challenges had a nonempty question compatible with their expected reason. This is a template-presence check, not independent human evaluation of dialogue quality.

No complete semantic-frame accuracy is claimed. Most cases have gold fields, not full span/operation-graph annotations. Relation probing covers a declared subset only.

## Failure analysis

The previous 52/52 regression scores do not transfer to this new wording. This does not measure an accuracy drop on identical data: the old batch was observed and used to refine the rules, while this batch was authored after the candidate was fixed.

The largest problem is incomplete recognition rather than excessive explicit clarification. Familiar task meanings expressed with different verbs or discourse structures often become unresolved. Examples include a request to assess whether a conclusion follows (fv06-028), adding tests for an implementation (fv06-038), and getting the user's task decision before acting (fv06-052). The model has no learned semantic generalization layer to recover these unsupported rule forms.

Two independent multi-output requests incorrectly proceeded:

- fv06-077: a recap of expedition notes plus an unrelated radio jingle was represented as one summarization operation.
- fv06-081: rewriting a notice plus building a separate HTML form was represented as one writing operation.

Both retained an optimistic complete flag after missing a second deliverable. This is more serious than abstention: the explicit-list and coverage checks do not establish complete instruction parsing for all conjunctions.

Unsupported variants also often remained unresolved, including composing and delivering an invitation through email (fv06-085). Although unresolved avoids selecting a supported task in this standalone experiment, it does not satisfy the required unsupported-request clarification behavior.

## Annotation issue discovered after execution

fv06-028 asks for one assessment of a supplied conclusion. Its relation probe was mistakenly assigned a two-operation supporting graph. That secondary probe is invalid; source premises are not a second requested operation. The request's supported reasoning/action label remains valid, and the extractor still incorrectly returned unresolved.

The locked cases, original 8/12 probe result and raw outputs are preserved. `annotation-issue.json` documents the issue and the sensitivity count of 8/11 after excluding that probe. No replacement example, relabeling of frozen inputs, re-inference or changed primary score occurred. This does not affect the failed screening conclusion.

## Protocol, provenance and limits

The batch contains 48 supported requests (12 per task), plus 12 in each of four challenge families, matching the earlier planned counts. A disclosed single editorial review assigned expectations before execution. The author knew the prior failures and implementation; this is not blinded independent evaluation or an externally collected benchmark.

Pre-run overlap checks scanned prior prompt-bearing JSON fields and Python test literals. Seven high lexical-overlap prompts and an additional close draft/send structure were replaced before inference; changes are logged. The final set had no normalized exact duplicates, and maximum token-set Jaccard was 0.5385. Familiar task families and ordinary command structures still recur. Lexical checks and prompt replacements do not prove semantic or statistical independence. The sample is synthetic, balanced and diagnostic, not representative of user traffic.

Cases, editorial review, audit and harness were hash-bound before predictions. Candidate 0.6 and all earlier project files were verified before and after. Each case was scored once. Errors would remain in the denominator. The runner refuses to overwrite run1.

This is standalone extraction validation. The earlier end-to-end promotion requirements involving learned-classifier rescues and final routing correctness remain unassessed. No offline integration adapter was introduced, no final selector run occurred and no provider answer quality, latency or cost was evaluated. Failure of the standalone gates is already sufficient to withhold integration.

## Preservation and next step

Everything ran locally with the Python standard library and no paid service, download, network lookup or provider call. All 352 pre-existing project files, including UI, original classifier/thresholds/selector, candidate artifacts, historical labels/results and frozen v3 evidence, remain byte-identical. Candidate rules and labels were not adjusted after results.

Retain extractor 0.6 as an experimental baseline. Before another implementation cycle, review whether a learned local scope detector or a substantially different parsing approach is needed instead of another collection of phrase exceptions. Keep unresolved, recognized clarification and incorrect proceed separate in all future reporting. This batch is now observed development evidence; any future tuning on its failures requires a new reviewed validation batch for a fresh claim.
