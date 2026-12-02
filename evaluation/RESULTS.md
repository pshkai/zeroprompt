# Current exam release results

Release exam-1.2, evaluated 2 December 2026. One current classifier and runtime; all final outcomes retained.

## Intent recognition

60 authored requests: 12 per supported task and 12 general-handling challenges. Current router **59/60 (98.3%)**; keyword baseline **36/60 (60.0%)**. All **48/48 supported requests** were correctly classified, with zero fallbacks. **11/12 challenges** deferred to general.

The remaining error is intent-56, “Which option is best for me?”: predicted reasoning despite missing options. This is a real scope limitation, not a successful clarification. No classifier tuning followed these scores. The unchanged classifier was rerun when the runtime clarification policy was finalized and produced identical outcomes; this is not a second independent experiment.

Pre-run exact-string review found no matches with 288 training examples, 100 known development requests or unit-test literals. Semantic families overlap. Labels and requests are AI-assisted authored and editorially reviewed, not an independent benchmark or blind human annotation.

## Targeted regression repair

All **100/100 known development requests** pass, including scene invention, plural photo captions, incident synopsis, corrected-location restatement and the fraction word problem. These are known regressions, not fresh accuracy. The classifier uses 288 balanced examples, operation features and unchanged 0.45 score / 0.15 margin thresholds. Plural text artifacts are distinguished from requests for actual media.

## Connected workflow and clarification

The final live suite has **28/28 expected workflow outcomes**, **24/24 generated answers**, **23/24 strict answer checks**, **4/4 expected blocks**, **4/4 Auto task labels** and answers from all 12 model IDs. Cases 1–24 are known regression requests; cases 25–28 are new context checks. A development live run informed clarification wording; only the final run is scored here.

All five clarification cases pass an interrogative-opening, single final question mark, length and missing-item check. Original targeted case live-17 now says “What text would you like me to improve?” The supplied-history case improves the provided bakery sentence rather than asking for it again. These are narrow checks, not comprehensive semantic validation.

Live-07 is the remaining strict answer failure: the summary included Gate 4 and 09:00 even though the request explicitly required omitting superseded details. The correct final details were also present; the exclusion constraint was still violated. No retry or rescoring was performed.

Final live run conservative generation cost: **$0.040032937**. Including the development live run, this improvement task used **$0.075115015**. Existing cumulative caps were not reset: OpenAI $2, OpenRouter $1. Final ledger totals: OpenAI $0.01570425; OpenRouter $0.256440725. Fable's predeclared request budget is $0.10; other defaults $0.05. Caps apply to this application, not account-wide fees.

## Limits and evidence

The UI is unchanged. Results measure authored English intent categories, explicit provider dispatch and narrow output properties. They do not establish universal correctness, optimal model choice, safety or cost savings. Generation is stochastic; source constraints can fail. General classification does not prove correct clarification. The package includes current raw outputs, protocol, hash manifest, overlap audit and known development regressions; no older model or evaluation snapshot is distributed.
