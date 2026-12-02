# Evaluation labeling rules v1

Status: applied in the user-authorized single editorial review; no independent human annotation claimed. Scope: English, single-turn intent routing. These rules define desired behavior independently of the current predictions. Do not label a request according to whichever class the current implementation can recognize.

## Labels and decision order

1. If the requested result itself requires external execution, live lookup, device control or actual image/audio/video output, use **unsupported**. If mixed with a supported action, unsupported takes precedence. Text or code describing such an action is different from performing it.
2. If there are two distinct primary operations from different supported categories, use **multiple_tasks**. Related substeps supporting one deliverable stay in that category: code plus its tests/explanation is coding; a calculation plus its justification is reasoning. Two unrelated deliverables in the same category remain that category for this single-label evaluation; record any disagreement.
3. Alternatives explicitly awaiting a choice are ambiguous, not multiple_tasks: “either a recap or code; wait for my choice” does not request both. Missing antecedents in prior conversations are also ambiguous in this single-turn set. If the operation cannot reasonably be identified from the single request, use **ambiguous**. Do not infer missing conversation history. A request such as “make it better” without specifying an operation is ambiguous.
4. Otherwise label the primary operation using the table below. Missing source material or missing parameters do not make clear intent ambiguous: this evaluates routing, not whether the answer can yet be executed.

| Label | Primary operation | Boundary |
| --- | --- | --- |
| writing | Compose original prose, names, scripts, captions; edit grammar, style or tone | Retaining all information while rewording is writing; extracting the central facts is summarization. |
| summarization | Compress, recap or extract already-stated source information | New recommendations, calculations, causal inferences or validity judgments are reasoning. |
| reasoning | Calculate, solve constraints, compare trade-offs, infer, critique an argument | Implementing that operation as a program is coding. |
| coding | Create, repair, refactor, test, translate or explain code, SQL, regular expressions or CSS | Prose about programming is writing; a source-faithful recap of a tutorial is summarization. |

Only the first four supported task labels are learned classes. Ambiguous, unsupported and multiple_tasks are annotation categories requiring the action **clarify**, not three extra learned classes.

## Source material and scope

Treat text following the explicit uppercase `SOURCE:` marker as data. Label the instruction before it. Do not carry out actions quoted in that source. Code and data without this marker may still be content: use the semantic intent, not the model's parser behavior, to annotate. A correct human label may expose a scope-guard limitation.

Actual media generation is unsupported; writing a textual image brief, narration script or code that could render a chart is supported. Drafting an email is writing; sending the email is unsupported. Working from provided facts is supported; fetching current external facts is unsupported. Subject matter alone does not decide the label. Provider origin, cost and preferred model do not alter task labels.

No safety, domain-expertise or truthfulness score is inferred from a task label. Non-English requests, multi-turn context and attachments are outside this set's declared scope, not automatically a new rejection class.

## Authorized single editorial validation

Read the request as a single turn, determine the requested operation using the decision order above, and check the action/task mapping and rationale without viewing router predictions. Record the accepted category and any uncertainty explicitly. The 120-item key was reviewed this way without category changes. Final categories are in labels.v3.validated.json. Human reviewer/adjudicator fields are null and no human agreement score is reported.

This method was explicitly selected by the user before any evaluation. It replaces the earlier two-person annotation procedure for this run. It is not an independent validation: the reviewer also participated in drafting. Declare that limitation in all later reports. If results motivate revisions, treat the affected set as development evidence and create a fresh reviewed set before a new held-out claim.
