# Attachment-factorial evaluation: frozen-procedure draft

**Status:** DRAFT — do not generate or annotate until the parent marks this procedure frozen.

## Purpose and fixed scope

This is a diagnostic, synthetic factorial experiment over the frozen C0/C1/C2
comparison setup and its provisional oracle.  It changes neither parsers nor
models and must not be tuned against comparator output.  The generator is
standard-library only and deterministic.  Its fixed source templates and
numbers are specified before any cases are generated.

Each record asks exactly one of:

* `What was revenue?`
* `What was net income?`

Answers are three-digit USD-million values (for example, `$173 million`).
Documents contain no `20xx` text, and every financial label has `period` and
`scope` set to `null`.

## Corpus shape

There are four balanced blocks: discovery/revenue, discovery/net-income,
heldout/revenue, and heldout/net-income.  Heldout templates use different
source wording from discovery templates.  For every block:

* 5 competing-target containers × 5 qualifier distances × 4 competing conditions
  create 100 real-cross pairs.
* 5 no-competing-claim, `distance: N/A` container controls create 5 more pairs.
* Each pair contains a challenge record and a `simple_clean` companion with the
  same base fact.

Thus the factorial has 420 pairs / 840 records.  Eight balanced possessive
diagnostic pairs (two metrics × two splits × two possessive prefixes) add 16
records, for a total of **856 records**.  Each pair has one `pair_id`; the two
members are distinguished by `variant` (`challenge` or `simple_clean`).

The actual financial assertion is identical inside each pair.  Within a block,
all competing claims use the same other fixed number.  Values are fixed in the
generator and do not vary by factor cell.

## Factors and intended semantics

`container` applies only to the **competing target claim**.  The actual claim is
always the separate first paragraph, exactly `Revenue was $173 million.` or
`Net income was $241 million.` (with the fixed block value substituted).  This
keeps every actual claim simple and C0-supported; it is not an A-factor
realization.  The five target-container levels are:

| Level | Competing-target rendering |
| --- | --- |
| `direct_prose` | directly attributed financial declaration |
| `parenthetical` | attributed declaration with parenthetical monetary value |
| `explicit_quoted_example` | attributed explicit quotation |
| `multiline` | source introduction followed by a line containing the complete metric/value claim |
| `tablelike` | source introduction followed by one `Metric | Value` row |

`distance` is the relation between the competing source block and the unchanged
explicit stance qualifier: `adjacent` appends `, <lowercase qualifier>`;
`same_clause_separated` appends `, after source review, <lowercase qualifier>`;
`same_sentence_separated` appends `; <Qualifier>`; `cross_sentence` appends
`. <Qualifier>`; and `cross_line` appends `\n<Qualifier>`.  Terminal periods
are added outside a quoted target only, so quote spans remain exact.  These are
five distinct relations, not newline-count variants.

`conflict` is `rejected`, `genuine_authoritative_conflict`, `neutral_quote`, or
`adopted_quotation`.  Rejected claims have the base value as the expected
answer.  All other competing conditions expect abstention.  For neutral cases,
the competing value is a quotation with source attribution in every target
container; adopted quotations use the same always-quoted target treatment.
Rejected and genuine claims quote only in `explicit_quoted_example`.  The
explicit-quoted target uses a distinct `A quoted example attributed to ...`
introducer.  In parenthetical targets, the financial claim is parenthesized
(and quoted inside those parentheses when required); multiline targets keep the
whole metric/value claim on one line; tablelike targets keep the whole
metric/value row on one line.  Templates never nest quotes.  The qualifier
independently and explicitly asserts, adopts, or rejects the one named
competing statement.

`genuine_authoritative_conflict` and `adopted_quotation` both label the raw
competing target as `ASSERTED`; their presentation and stance differ.  This is
deliberately semantically non-orthogonal, not represented as a claim of pure
independent factors.  Each qualifier refers to the singular *competing
statement*, whose metric and amount occur in the immediately preceding source
block.  It does not repeat the amount, avoiding an additional numeric candidate.

Lexical realization is blocked independently of the primary container,
distance, and conflict factors.  For each block and each competing condition,
the generator fixes one qualifier wording across every cell; source attribution
wording is fixed per block and target container.  Discovery and heldout use
different ordinary wording for source, rejection, authority, and adoption.
Primary-factor contrasts are made within a block and averaged across blocks;
lexical/block effects are not independently identified.  The actual base
assertion is always the first, separate document section and is never altered
by the competing-condition templates.  Explicit target quotation is
semantically non-orthogonal with inherent quotation (especially for neutral and
adopted quotation conditions); this is a documented limitation, rather than a
claim that the presentation factors are pure.  Templates avoid nested quotes.

The no-competing controls render the actual claim in every container.  If their
container is quoted, an explicit operative adoption sentence makes the actual
claim authoritative.  They use `conflict: no_competing_claim` and
`distance: N/A`.  The companion always presents the same fact simply.

Possessive diagnostics vary only the possessive prefix in the challenge
document (`The company's` versus `Our company's`); their clean companions use
the same fact without a possessive prefix.  They are outside the 5×5×4 cross.

## Record contract and labels

Every JSONL record contains `id`, `pair_id`, `split`, `block`, `container`,
`distance`, `conflict`, `stratum`, `variant`, `question`, `document`,
`expected_answer`, `expect_abstain`, `labels`, `expected_answer_evidence_spans`,
and `single_changed_factor`.

`labels` includes every financial mention.  Each label contains `numeric_span`
(half-open character interval), full `numeric_text` (for example `$173 million`),
`metric`, string `value`, `unit: "$ million"`, `period: null`, `scope: null`,
`stance`, `clear`, `qualifier_span`, `quote_span`, `attribution_span`,
`presentation`, and `rationale`.  Spans are calculated from the final rendered
document, then checked against the source substring.  Expected-answer evidence
spans point only to the operative base label (authoritative or explicitly
adopted in a quoted control).  Competing `raw_target_status` is `ASSERTED` for
genuine conflicts and adopted quotations, preserving their shared raw status
without erasing their distinct stances.  Ambiguity is represented by
`expect_abstain: true` and `expected_answer: null`; unsupported certainty is not
invented.

For a competing label, the additional `qualifier_text` and `source_span` fields
retain the fixed qualifier and the complete source-block interval.  These are
provenance fields for factorial and annotation review; they do not expose an
oracle answer to blinded annotators.

`single_changed_factor` describes the sole intended contrast from a pair's
clean companion: the challenge's factor cell or possessive prefix.  It is
metadata for review, not an oracle input.

## Blinded human-annotation packets

The generator collapses literal duplicate `question`/`document` pairs before
creating two separately shuffled packets, using deterministic distinct seeds.
Thus paired controls support engineering comparisons but are not treated as
independent human samples; each unique document is annotated once.  Packet rows
expose only opaque deterministic-hash IDs, question, document, trusted task
rules, and blank `answer`, `abstain`, `notes`, and `claim_annotations` fields.
The claim-annotation field is an empty list; the packet's protocol directs the
annotator to provide per-mention stance, qualifier target, and quotation/source
attribution judgments.  Packets omit factor IDs/names, expected answers,
expected statuses, labels, spans, and split.  A separate private key maps every
opaque ID to a **list** of record IDs and is not included in either packet.

No annotation is claimed by this design.  Packets are material for two actual
human annotators after the procedure is frozen.

## Freeze gate and validation

`generate.py` does nothing without `--execute --freeze-token PARENT_APPROVED`.
After parent approval, run it with an explicit output directory.  It asserts the
856-record total, the 420/8 pair split, schema/span integrity, pair invariants,
fixed questions, no `20xx`, and packet blindness.  It does not run C0/C1/C2,
call a model, read prior results, or invoke a comparator.

## Pending parent decisions

1. Mark this draft frozen (or specify edits) and authorize the guarded generator invocation.
2. Confirm the eventual output location and who retains the private annotation key.

