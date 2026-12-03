# Current exam release results

Release exam-1.4, 3 December 2026. One current implementation and current staged evaluation; raw provider answers are retained.

## What changed

Temporary generation HTTP 429 errors can receive at most one retry of the same model. Retry-After is honored up to five seconds; a longer delay stops automatic recovery. Absent headers use a short jittered wait. Quota/credit errors, authentication errors and uncertain timeouts are not retried. Combined reservations must fit the request budget; each attempt also checks the cumulative cap. Uncertain failed reservations remain counted. Every attempt is recorded; no model substitution occurs.

On a missing-context route without conversation history, the formatter may remove a recognized harmless preamble, convert a narrowly recognized polite request into a question, or preserve the model’s named missing object when a pronoun-only question would lose it. Warnings, refusals, substantive explanations and multiple questions are preserved. Original provider text remains available. This is deterministic formatting, not another model call or a prepared-answer bank.

## Actual provider calls and local formatting replay

The final provider run covered 25 requests: all 12 model slots, two Auto tasks, seven clarification cases, supplied history, verbatim preservation and two constraint blocks. All **25/25 workflows** succeeded; **23/23 answers** were generated, **2/2 blocks** passed and **2/2 Auto labels** matched. Every generation used one attempt, so no actual rate-limit recovery was observed in this run.

Two earlier live runs informed development. After inspecting the final provider responses, acknowledgement handling was extended and current formatting was replayed locally on the recorded raw text. Cases and answer checks were not changed. Only output_format.py differs from the provider-run source hashes; the manifest preserves that distinction. These are staged regression results, not fresh independent end-to-end accuracy. Verification reproduces normalization and raw/final answer checks without API calls.

Current strict score: **22/23 (95.7%)**. All seven clarification answers meet the question-form requirements. Live-41 says “What are you choosing between?” It fails the predeclared cue-word list despite being a useful question. That strict failure is retained, not rescored. Supplied-history and verbatim-preservation checks pass. These observations do not establish general factual correctness or universal formatting coverage.

## Simulated resilience tests

**8/8 test methods passed**, with mocked provider calls, mocked sleeping and temporary local ledgers. They cover transient 429 then success, repeated 429 exhaustion, long Retry-After, combined request budget, cumulative-cap exhaustion, quota/timeouts/authentication, error/header parsing and clarification preservation/conversion. No credentials or real provider failures are used. This demonstrates implementation behavior under simulation, not live provider availability. All 61 offline application tests also pass.

## Intent regression and baseline

The unchanged classifier/scope rules score **28/28** on known authored regression requests; keyword baseline **14/28**. The sample has four cases per supported task and 12 general-handling challenges. Known development requests pass 160/160. These are regressions, not unseen accuracy. Editorial labels and related task families limit external validity.

## Spending and limitations

Final provider run cost: **$0.039053122**. Including two development runs, this improvement task used **$0.157276810** in accounted spending. Existing caps were not reset: OpenAI $2 (accounted $0.03399125), OpenRouter $1 (accounted $0.443999743). Caps apply to this application, not account-wide billing. Fable request budget $0.10; others $0.05; output limit 1,024.

Provider limits can persist beyond the retry bound; quota/budget exhaustion still blocks safely. The formatter deliberately preserves unfamiliar or substantive text, and cannot guarantee every future wording. Results do not prove optimal model choice, safety or cost savings. The UI is unchanged; no older implementation/model snapshot is distributed.
