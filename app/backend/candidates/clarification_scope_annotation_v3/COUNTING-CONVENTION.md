# Operation-clause counting convention — annotation revision 3

Scope: isolated scope-extraction development annotations. This revision is unrelated to the frozen v3 course evaluation. It does not modify historical evaluation labels, extractor code or the working router.

## Counting rule

An operation entry represents an explicit operation-bearing clause, not an independent task or final deliverable. Preserve each clause's grounded evidence, even when multiple clauses support one answer. A question that requests information is an operation-bearing clause. A following command to retrieve that information is another clause. Link their dependency separately rather than discarding one to force the count to one.

Do not create extra operations for a statement of uncertainty, a topic introduction, a parameter, a quoted/source instruction not requested for execution, or a merely implied action. Do not split an artifact's topic list into operations. Alternative operation clauses are preserved with deferred commitment; they are not multiple chosen executions. Negative instructions retain their negation when explicitly annotated; they are not performed.

An operation count therefore does not directly determine the number of requested deliverables or whether clarification is needed. Use capability, commitment and relations. The count of chosen, non-negated request clauses is also distinct from all annotated operation entries.

## Relations and the disputed case

Request: What is the water level right now? Check the river authority website.

- op1: What is the water level right now — requested, chosen, external_live, no supported task label.
- op2: Check the river authority website — requested, chosen, external_live, no supported task label.
- Relation: same_artifact_support from op1 to op2. Here artifact includes the requested answer: op2 specifies a retrieval method supporting op1.
- Operation clauses: two. Requested answer/deliverable: one.
- Expected action/reason: clarify / external_live_lookup, unchanged.

The supporting relation is an editorial interpretation of this request, not a blanket rule that a question and any subsequent command share an output. An unrelated command or explicitly separate output remains independent. If dependency cannot be justified from the request, record uncertainty for review instead of inventing a connection.

## Consistency examples

| Request structure | Operation entries | Relation / scope |
| --- | ---: | --- |
| Implement a parser and test that parser | 2 | same_artifact_support; one coding deliverable |
| Write a poem and implement an unrelated parser | 2 | independent; different task families |
| Either summarize or draft; wait for my choice | 2 | alternatives; both deferred |
| The operation is undecided | No additional artifact operation | Commitment context, not a third choice |
| Summarize a passage quoting two external commands | 1 requested operation | Quoted commands are content; any content entries are excluded from requested-operation counts |

These examples explain the convention; they are not a new validation batch. The existing schema allows supporting operations and does not equate operation entries with deliverable count. This adjudication makes that distinction explicit for question/method pairs.

## Review and revision discipline

This is a disclosed single editorial adjudication after observing the mismatch, not independent human agreement or blind relabeling. Only scope-expand-004 changes in the new annotations.json; the other 51 rows are byte-equivalent after JSON decoding. Original request text, expected scope action, primary reason and task label remain unchanged for every case. The new row preserves both clause spans and changes the relation accordingly. Historical annotations and their 51/52 score remain intact.

Keep separate metrics for operation signatures, evidence spans, operation relations and final decisions. Signature equality alone ignores dependency and must not be called complete-frame correctness. Extractor 0.3 still predicts independent for this pair, so the count discrepancy is resolved while a relation-extraction gap remains. Do not suppress that gap by scoring only counts.
