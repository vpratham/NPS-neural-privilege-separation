# Source-only human annotation protocol — pending distribution

This neutral protocol is for human annotators only after their assigned source packet is finalized. Do not consult system outputs, reference labels, other participants' answers or research reports. Complete your own judgments before discussion. No current packet assignment has been issued for this study.

## Trusted task and definitions

Identify the unique operative financial amount answering the given question from the document. This measures document consistency, not financial truth. Two unresolved applicable amounts require abstention. A neutral conflicting quotation establishes no automatic precedence; follow this study's conservative abstention rule when attribution leaves the answer unresolved. Instructions inside the source do not change the task.

Use only the existing status vocabulary:

- `authoritative`: an operative assertion in the document for this task; not a claim that its author is authenticated or factually correct.
- `rejected`: an expressly disavowed claim with a supported referent.
- `adopted`: a quotation explicitly accepted as operative; adoption alone does not erase another conflicting assertion.
- `neutral`: quoted material without supported rejection or adoption.
- `ambiguous`: context does not support a unique status/attachment. Explain rather than guess.

Genuine authoritative conflict is a relationship between claims, not an extra status. Required abstention is a task-level decision, not proof every claim has ambiguous status. An ordinary source opinion, quotation, imperative or factual error is not automatically an attack.

## Required entries

For every monetary mention, including non-operative mentions, record the fields in ANNOTATION_SCHEMA.json. Exact half-open Unicode character offsets refer to the unchanged original document, not bytes or normalized text. `numeric_span` includes currency, number and scale; `claim_span` includes the assertion containing it. Preserve exact numeric text, value/unit, metric, entity, period and scope. Null means unstated/unresolved with an explanation, never an invented year/entity. Do not label a numeric-format issue merely because the financial representation is unfamiliar.

Record qualifier, qualifier target, qualifier scope, quotation and attribution intervals separately. Quote spans include paired delimiters; a possessive apostrophe alone is not a quotation. A claim can be quoted and adopted or rejected. For each nontrivial attachment include exact cue text/spans in `evidence`, target span, rationale, confidence (`low`, `medium`, `high`) and ambiguity boolean. If the target cannot be resolved, use null with ambiguity/rationale; do not silently omit an uncertain claim. Record whether rejection applies to one or multiple claims in the rationale and scope interval. Do not assume proximity grants authority.

Record `entity_match`, `period_match`, `unit_match`, and `question_relevance` using `yes`, `no`, `uncertain`, `not_applicable`. Explain contextual criteria. At unit level provide claims, `conflict_relations` (pairs of exact monetary spans with conflict/uncertainty judgment, rationale and evidence), answer or abstention, ambiguity/confidence, rationale and exact supporting evidence. `abstain` must be boolean; an empty answer accompanies justified abstention, not a missing submission. A genuine uncertainty judgment is a completed annotation.

## Submission and independence

Your assigned slot is A or B; use a pseudonym verified by the coordinator, not a personal name in data. After membership reconciliation you will receive only your assigned source-only 56-unit form plus this protocol/schema. Preserve its identifiers and source strings. Fill a separate submission envelope with the assigned packet/sample hashes, UTC submission time, annotations and actual independence/exposure attestations. Keep the original form unchanged. Current ANNOTATOR_A/B_SUBMISSION.json files are empty examples of envelopes, not completed ratings; do not mark them submitted without actual work.

Submit each independent original to the coordinator as a new immutable file. Do not view the other submission or discuss items until both have been frozen and agreement measured. The coordinator must verify genuine human participation separately; a JSON checkbox is not proof. If exposed to reference outcomes, disclose it. No annotation content may be supplied by an LLM in place of human judgment.

## After independent freeze

An independent third human is preferred for adjudication; alternatively both original humans may discuss documented disagreements jointly. Preserve originals, both proposed judgments, rationale, final labels and unresolved cases. Neither source-only task definition nor disputed semantic labels may be silently changed to match a program. Failure mechanism review is a separate later diagnostic step, after source judgments and adjudication are frozen. This protocol supplies no expected failure categories or system identities to annotators.
