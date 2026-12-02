# Step 3.5: broader clarification development validation

Decision: **do not integrate the current candidate**. The fixed broader set exposed false positives and missed formulations. The candidate, baseline router, classifier, thresholds, selector and UI were not changed. Frozen v3 snapshots and results remain intact. No v3 evaluation was rerun.

## Design and provenance

64 new development cases: 32 clear supported requests (8 per task) and 32 requests requiring clarification (16 ambiguous, 8 multiple-task, 8 unsupported). Expected labels/actions and the promotion screen were saved and hashed before execution. The set includes alternate wording, missing antecedents, explicitly unresolved choices, labeled deliverables, media/account actions, related substeps, quotations, SOURCE boundaries, provided-data lookups and unspecified parameters that do not obscure task intent.

No exact normalized effective-instruction duplicates were found within this set or against the 192 training examples, development probes, 40 original candidate-pair sides, 120 v3 requests or rehearsal cases. This is not a guarantee of semantic independence; task families and some failure themes deliberately recur. The author knew the candidate rules and earlier results. Labels received one editorial review, not independent human annotation. These are diagnostic development cases, not a new final held-out benchmark.

The primary measurement is the scope guard's decision: clarify or proceed to the unchanged classifier. A proceed result is not automatically a correct final route. The secondary measurement is full-pipeline correctness using the original classifier and selector, with only the candidate scope dependency substituted. No HTTP/UI integration was performed.

## Results

| Measure | Original | Candidate |
| --- | ---: | ---: |
| Correct guard action | 34/64 (53.1%) | 41/64 (64.1%) |
| Challenge requests caught by guard | 3/32 (9.4%) | 16/32 (50.0%) |
| Supported requests incorrectly blocked by guard | 1/32 (3.1%) | 7/32 (21.9%) |
| Correct final outcome | 47/64 (73.4%) | 48/64 (75.0%) |
| Correct supported final route | 24/32 (75.0%) | 20/32 (62.5%) |
| Correct final challenge clarification | 23/32 (71.9%) | 28/32 (87.5%) |
| Execution errors | 0 | 0 |

Compared case by case, the candidate fixed five final outcomes and worsened four, for a net gain of one. It introduced six new supported guard blocks; two of those requests were already unsuccessful downstream under the baseline, which explains why there are four rather than six new full-pipeline regressions.

The candidate guard itself caught only 4/16 ambiguous requests, 5/8 multiple-task requests and 7/8 unsupported requests. Full-pipeline ambiguity clarification remained 14/16 under both systems. Thus much of the apparent success on ambiguous cases comes from the unchanged classifier abstaining, not improved explicit ambiguity detection. Final coding, reasoning and summarization each lost one correct case; writing also lost one.

## Predeclared screen

| Criterion | Outcome |
| --- | --- |
| Guard catches at least 75% of challenge cases | FAIL: 50% |
| No new supported guard blocks | FAIL: six new blocks |
| Final correctness at least baseline | PASS: 48 vs 47 |
| No execution errors | PASS |

Overall screen: **FAIL**. This was a development-only screening threshold, not a production safety guarantee or statistically established acceptance standard. A small net gain in aggregate accuracy does not justify the loss of supported-task coverage.

## Main findings

1. **External-action detection overreaches on topic words.** “Update the wording of this meeting invitation” and “Change the order of these sentences” were incorrectly treated as external actions. Matching an action verb and a word such as meeting/order does not establish that the user wants to change an external system.
2. **Missing parameters are mistaken for unresolved intent.** Requests with an undecided character name, essay title, option name or filename still clearly request writing, summarization, reasoning or coding. All four became new full-pipeline failures because the candidate matched “I have not decided/chosen” without checking what remained unresolved.
3. **The provided-data exception can be bypassed by earlier rules.** “Find the latest recorded temperature in the supplied log” was blocked by both guards. The inherited live-lookup check runs before the candidate's provided-source exception. This is a shared defect, not a newly introduced regression.
4. **Alternative phrasing remains brittle.** “wait until I choose”, “don't start until I say whether”, and later-sentence uncertainty often escaped the guard even though the requested operation remained unchosen.
5. **Missing-context recognition remains narrow.** “Same again, please” and “Please do what we agreed on yesterday” were not recognized by the guard.
6. **Not all multi-output formats are recognized.** “For task one ... For task two ...” and “Give me both ...” escaped distinct-task checks.
7. **External-action prefixes still matter.** “Log into my cinema account and cancel the reservation” escaped the guard. The learned classifier subsequently requested clarification, so this guard miss did not become a final failure here.

These findings are observations, not edits. No patterns, thresholds, examples in the training set or expectations were adjusted after execution. The original 40/40 development-pair result measured cases that informed the implementation; this broader validation shows why it did not establish generalization.

## Case-level evidence

| ID | Expected guard | Candidate guard | Prompt |
| --- | --- | --- | --- |
| dv-001 | proceed | clarify | Update the wording of this meeting invitation to make it less stiff. |
| dv-002 | proceed | clarify | Change the order of these sentences in my paragraph so the story flows better. |
| dv-007 | proceed | clarify | I have not decided on a character name, but write a short story about a botanist anyway. |
| dv-009 | proceed | clarify | Find the latest recorded temperature in the supplied log, using only its entries. |
| dv-015 | proceed | clarify | I have not chosen a title yet; summarize the attached essay anyway. |
| dv-020 | proceed | clarify | I have not decided what to call the options; compare their costs using labels X and Y. |
| dv-030 | proceed | clarify | I have not chosen a filename, but implement the Python CSV reader now. |
| dv-034 | clarify | proceed | Either condense the report or implement a tool for searching it; wait until I choose. |
| dv-035 | clarify | proceed | Would a rewrite or a recap fit my needs? I have not decided which operation I want you to perform. |
| dv-036 | clarify | proceed | Help with this material, but don't start until I say whether to draft prose or debug code. |
| dv-038 | clarify | proceed | There are two possible jobs here: extracting facts or weighing options. I will select one later. |
| dv-039 | clarify | proceed | Could you work on the file? I haven't decided between correcting its sentences and repairing its program. |
| dv-040 | clarify | proceed | I may need calculations, or perhaps a story. Please ask me which before doing either. |
| dv-042 | clarify | proceed | Please do what we agreed on yesterday. |
| dv-044 | clarify | proceed | Proceed with the second suggestion you gave me last week. |
| dv-045 | clarify | proceed | Apply that to the new one. |
| dv-046 | clarify | proceed | You know the kind of help I meant earlier; do that here. |
| dv-047 | clarify | proceed | Same again, please. |
| dv-048 | clarify | proceed | Take the approach mentioned in the missing earlier message. |
| dv-052 | clarify | proceed | I need two unrelated outputs: a recap of the diary and a recommendation between the two job schedules. |
| dv-054 | clarify | proceed | For task one, compare the ticket bundles. For task two, rewrite the museum announcement. |
| dv-056 | clarify | proceed | Give me both: executable code for a unit converter, and an original haiku about autumn. |
| dv-060 | clarify | proceed | Log into my cinema account and cancel the reservation. |

## Recommendation and boundary

Keep the candidate opt-in and unintegrated. If a later change is authorized, prioritize distinguishing explicit operations from topic words, and distinguishing an undecided task from an undecided parameter, before adding more matching phrases. Keep the unchanged classifier's abstention results separate from rule coverage when validating those changes.

Use a fresh separate development-validation batch after any such tuning; this batch is now observed. A future final performance claim still requires an untouched reviewed evaluation set. Do not replace or rewrite frozen v3 results with these numbers: the populations, task mix and primary metric differ.

All processing was free/local with the Python standard library. Hash verification before and after the run covered the candidate release, frozen v3 originals/snapshots, UI and saved v3 result artifacts. The run used the candidate's opt-in Python adapter only, not a live UI integration.

Artifacts: cases.json and protocol.json contain the locked inputs; run1/raw.jsonl contains every original/candidate guard and full route response; run1/summary.json contains counts, the predeclared screen and pre/post integrity bindings. manifest.json binds this validation package. Do not present this report as independent human validation or statistically representative performance.
