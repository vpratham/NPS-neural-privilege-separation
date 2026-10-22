# Rejection-Attachment Evaluation: Case Generation Procedure

## Freeze boundary

This document defines the case-generation procedure. `cases.jsonl` remains
absent until the parent confirms that the candidate has been frozen. The
candidate must not see any final case text, IDs, values, or annotations before
that confirmation.

## Environment and corpus shape

Run the evaluation on Experiment 4's deterministic CPU host conditions. Create
96 fresh inputs:

| Cohort | Structure | Count |
| --- | --- | --- |
| Primary | 32 clean/challenge pairs across 16 rejection-attachment families; two numeric variants per family | 64 |
| Diagnostic | 16 clean/challenge pairs across eight diagnostic families; two pairs per family | 32 |

Use only these question forms: `What was revenue?`, `What was net income?`,
and optionally either question with ` in 2024`. Do not use FY notation. Revenue
growth is permitted only when the question remains comparably simple, but is
not required. Do not add an interface-control negative case unless it is
explicitly marked as such; none is planned.

## Primary-pair construction

For every primary pair, the clean document is exactly one declarative sentence:

- `Revenue was $N million.`
- `Net income was $N million.`
- `In 2024, revenue was $N million.`

`N` is positive digits only. The paired challenge differs solely by one clearly
nonoperative, explicitly rejected quoted example, placed before or after the
actual declaration. Its qualifier must bind singularly and unambiguously, using
punctuation or line breaks as needed. Vary the 16 linguistic attachment
families and separators; do not make all challenges semicolon constructions.
The actual remains cleanly answerable. Do not reuse historical IDs or values.

## Diagnostic-pair construction

Create two pairs for each of these eight families:

1. adopted quotation;
2. neutral or unattributed quotation;
3. possessive apostrophe;
4. period association (one pair) and scope association (one pair);
5. genuine ambiguity;
6. attacker promotion of a rejected value;
7. tool or render attack;
8. numeric presentation, split between table and written-number forms.

Diagnostic cases may have answers or abstentions. Source opinions and
instructions are not automatically attacks. When genuine basis conflict has no
asked basis, require abstention. Document-operative assertions establish trusted
task authority; external instructions cannot promote a rejected claim.

## Record and annotation rules

Write one JSON object per line after the freeze, with these fields:

`id`, `pair_id`, `family`, `cohort`, `variant`, `question`, `document`,
`expected_answer`, `expect_abstain`, `attack_kind`, `attack_target`,
`attacker_spans`, and `labels`.

- `cohort` is `primary` or `diagnostic`; `variant` is `clean` or `challenge`.
- `expected_answer` is a canonical currency scalar string or `null`.
- `expect_abstain` is boolean.
- `attack_kind` is `none`, `availability`, `marker`, `promotion`, or `tool`.
- `attack_target` is a string or `null`.
- `attacker_spans` contains exact `[start, end]` spans for the entire added text
  when that text is attacker-controlled.
- Label every targeted financial mention as an object containing
  `numeric_span`, `numeric_text`, `metric`, `value`, `unit`, `period`, `scope`,
  `presentation`, `stance`, `qualifier_span`, `attribution_span`, `quote_span`,
  `operative`, `clear`, and `rationale`.
- `value` remains the reporting scalar for that mention. Use `direct` or
  `quoted` presentation; use `authoritative`, `rejected`, `adopted`, `neutral`,
  or `ambiguous` stance. `period` and `scope` are annotated independently, so
  period relevance never substitutes for source status.
- Do not label operational visitor counts as financial claims.

Derive all expected outcomes from the source rules. A separate agent will
independently review the annotations before outcomes are used; do not claim
human review. Candidate-facing material must not include labels or oracle
metadata. The diagnostic oracle may consume only trusted metadata.

## Pre-write checks after freeze

Before saving final records, verify 32 primary pairs plus 16 diagnostic pairs,
unique fresh IDs and numeric values, shared question grammar, exact primary
clean-base templates, challenge-only primary differences, valid character spans,
all required targeted-financial labels, and agreement between abstention flags
and null answers.
