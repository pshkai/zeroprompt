# Proposed-label and semantic-overlap review

Status: completed single editorial review; not an independent team review, final freeze or evaluation run.

## Findings

All 120 requests were reviewed for requested operation and related examples. No category reassignment was required under the stated single-turn intent rules. Two prompts required clearer wording before their proposed categories were defensible: eval-095 now explicitly asks for a Python function (coding, rather than a potentially mathematical function), and eval-098 explicitly asks for compression of stated facts (summarization, rather than potentially original catalogue prose). Category counts remain 20/20/20/20/15/15/10.

29 other requests were replaced because they closely reused development templates. Examples missed by lexical checking included nonterminating recursion (dev-coding-3), off-by-one indexing (dev-coding-6), chart-generation code (coding-47), restaurant booking (dev-needs_clarification-7), buy-versus-rent comparisons (reasoning-03) and rain poems (writing-09). In total, v2 changes 31 prompts and retains 89; v1 and its earlier preflight record remain untouched. The full old/new text, reason and source reference are in semantic-revisions.v2.json.

Every v2 item has a request-specific labeling rationale and a disposition in semantic-review.v2.json. labels.v2.json contains those rationales, but human reviewer, adjudicator and final-category fields remain blank. No human agreement statistic or label approval is claimed.

## Retained overlap and limits

A new sentence is not necessarily a new semantic test. This remains an authored within-task sample with familiar intent families; it is not a held-out-intent benchmark. Known scope boundaries are deliberately represented and recorded, including quoted instructions after SOURCE:, code that could generate media, actual media requests, booking, extraction and multi-task composition. These cases cannot support claims about discovering wholly unfamiliar intents.

Some retained requests remain closely related at the subskill level: SQL aggregation (eval-007), interview compression (eval-048), incident-fact extraction (eval-084), actual media creation (eval-067/097/105), and apology composition (eval-083). Their family overlap is disclosed, not certified away by a low similarity score. Team reviewers must decide whether to keep them as within-family coverage or replace them under a stricter semantic holdout standard before freezing. This is an explicit remaining review issue, not a clean-independence claim.

The 15 ambiguous requests largely express missing intent. They are different phrasings of a narrow phenomenon, not 15 independent types of ambiguity. The 10 multiple-task examples also share a structural pattern. Keep subgroup counts visible and avoid treating the authored sample or ordinary binomial intervals as evidence of population-wide performance. Future expansion could include competing interpretations and more implicit multi-task phrasing, but must occur before predictions and be reviewed independently.

Source-content changes alone do not create classifier input novelty: the pipeline ignores text after SOURCE: for intent classification. In retaining source examples, the rationale is human-label clarity and boundary coverage, not a claim that different quoted facts create independent instruction templates.

## Material inspected

- All 192 training requests and 32 development probes, with stable source IDs.
- The 14 rehearsal cases, the existing browser demo prompts and backend example request.
- Python test string literals (read with AST parsing, never executed), scope regression examples and the JavaScript frontend-test prompts.
- All 120 candidate requests, proposed labels, labeling rules and the predeclared protocol.

The revised lexical audit also scans JavaScript test strings and backend example files, which the original audit omitted. Python AST extraction handles quoted strings more accurately than a regular-expression scan. JavaScript extraction remains approximate. No embedding service, external model, provider API or router inference was used.

## Files and next boundary

Use requests.v2.json and labels.v2.json as the current candidates. semantic-review.v2.json provides the 120-item ledger; semantic-revisions.v2.json provides the 31 edits; dataset-audit.v2.json supplies lexical checks, not semantic approval. review-manifest.v2.json records draft hashes and confirms runtime/UI preservation; it is expressly not a final freeze.

Before freezing: two team members independently annotate the label-free v2 request list, adjudicate disagreements, and resolve the retained overlap families above. They should not read this label-bearing review or the proposed key before their blind pass. If the team chooses a stricter semantic split, replace the flagged families and review those replacements before any prediction. The user can subsequently authorize the final freeze. Evaluation has not been run; all runtime, training, profile and interface files are unchanged.
