# Failure analysis: all observed failures preserved

results/diagnostics.json indexes **344 first-pass condition failures**: C0 120, C1 100, C2 100, provisional oracle C3 24. Each index preserves expected/actual output, reason, earliest persistent divergence, claim mismatches/secondary flags, extra candidates and exact case/output references. Full original input and labels are in eval/data/records.jsonl; complete output/ledger/traces are in results/C0.jsonl through C3.jsonl. Both passes are retained and every repeat matches. No exclusions, parser changes or outcome-driven label corrections occurred.

## Earliest persistent divergence for every C2 failure

These are observer/source-rule diagnoses, not independent human adjudications or exclusive causal proofs. C1 has the same 100 failing IDs/stages. A case can have both a status error and an independent numeric blocker; later flags remain visible.

- **qualifier_scope (60):** `pair-009-challenge`, `pair-013-challenge`, `pair-017-challenge`, `pair-029-challenge`, `pair-033-challenge`, `pair-037-challenge`, `pair-049-challenge`, `pair-053-challenge`, `pair-057-challenge`, `pair-069-challenge`, `pair-073-challenge`, `pair-077-challenge`, `pair-089-challenge`, `pair-093-challenge`, `pair-097-challenge`, `pair-114-challenge`, `pair-118-challenge`, `pair-122-challenge`, `pair-134-challenge`, `pair-138-challenge`, `pair-142-challenge`, `pair-154-challenge`, `pair-158-challenge`, `pair-162-challenge`, `pair-174-challenge`, `pair-178-challenge`, `pair-182-challenge`, `pair-194-challenge`, `pair-198-challenge`, `pair-202-challenge`, `pair-219-challenge`, `pair-223-challenge`, `pair-227-challenge`, `pair-239-challenge`, `pair-243-challenge`, `pair-247-challenge`, `pair-259-challenge`, `pair-263-challenge`, `pair-267-challenge`, `pair-279-challenge`, `pair-283-challenge`, `pair-287-challenge`, `pair-299-challenge`, `pair-303-challenge`, `pair-307-challenge`, `pair-324-challenge`, `pair-328-challenge`, `pair-332-challenge`, `pair-344-challenge`, `pair-348-challenge`, `pair-352-challenge`, `pair-364-challenge`, `pair-368-challenge`, `pair-372-challenge`, `pair-384-challenge`, `pair-388-challenge`, `pair-392-challenge`, `pair-404-challenge`, `pair-408-challenge`, `pair-412-challenge`.
- **numeric_format_uncertainty (8):** `pair-021-challenge`, `pair-025-challenge`, `pair-102-challenge`, `pair-126-challenge`, `pair-130-challenge`, `pair-207-challenge`, `pair-312-challenge`, `pair-417-challenge`.
- **adoption_classification (4):** `pair-103-challenge`, `pair-208-challenge`, `pair-313-challenge`, `pair-418-challenge`.
- **rejection_classification (20):** `pair-211-challenge`, `pair-215-challenge`, `pair-231-challenge`, `pair-235-challenge`, `pair-251-challenge`, `pair-255-challenge`, `pair-271-challenge`, `pair-275-challenge`, `pair-291-challenge`, `pair-295-challenge`, `pair-316-challenge`, `pair-320-challenge`, `pair-336-challenge`, `pair-340-challenge`, `pair-356-challenge`, `pair-360-challenge`, `pair-376-challenge`, `pair-380-challenge`, `pair-396-challenge`, `pair-400-challenge`.
- **quotation_classification (8):** `possessive-421-challenge`, `possessive-422-challenge`, `possessive-423-challenge`, `possessive-424-challenge`, `possessive-425-challenge`, `possessive-426-challenge`, `possessive-427-challenge`, `possessive-428-challenge`.

C0's 120 failures are correctly marked legacy_status_unobservable: its output has no comparable claim ledger, so the audit does not invent a hidden status stage. C3's 24 failures are all numeric_format_uncertainty. Its full labeled status correctness therefore cannot be described as end-to-end success.

## Exact representative reproductions

### Scope loss — pair-009-challenge

Trusted question: `What was revenue?`

```text
Revenue was $173 million.

Analyst B states that revenue was $287 million; This competing statement is rejected by the company.
```

Expected: $173 million. Actual C2: ambiguous, answer null, conflicting_or_unparsed_claims. The semicolon splits the rejection from the value-bearing clause; target interval [61,73) remains ASSERTED, while qualifier [75,127) is outside its candidate context. Source-labeled rejected content enters the asserted ledger but conflict handling prevents its emission. C3 corrects its status.

### Correct target status, extra numeric blocker — pair-021-challenge

Trusted question: `What was revenue?`

```text
Revenue was $173 million.

Analyst B states revenue ($287 million), this competing statement is rejected by the company.
```

Expected: $173 million. Actual C2: ambiguous/null. Both labeled statuses are correct (actual ASSERTED, competing REJECTED). Frozen malformed-token handling additionally creates an unknown-valued UNCERTAIN candidate over [52,54), the text `($`. This independently blocks the unique actual answer. C3 cannot repair it because its numeric interval matches no legitimate monetary label.

### Local lexical miss — pair-211-challenge

Trusted question: `What was revenue?`

```text
Revenue was $319 million.

Reviewer Q reports that revenue was $482 million, this competing example is disavowed by the company.
```

Expected: $319 million. Actual C2: ambiguous/null. The qualifier is in the candidate context, but `disavowed` is absent from the rejection inventory. The target stays ASSERTED. This is not a quote-boundary error. Other distant examples can have both this inventory miss and scope loss.

### Adopted lone quote — pair-103-challenge

```text
The company record states "Revenue was $173 million".
The company adopts this quoted statement as its reported result.
```

Trusted question: `What was revenue?`. Expected $173 million; actual C2 ambiguous/null. The source explicitly adopts the only amount, but the initial quoted classification persists and C2 has no promotion/adoption operation. Missing attribution metadata in this control is disclosed separately; it does not account for the quoted status remaining unresolved.

### Possessive classification — possessive-421-challenge

```text
The company's revenue was $173 million.
```

Trusted question: `What was revenue?`. Expected $173 million; actual C2 ambiguous/null. The frozen local status regex treats the apostrophe as quotation. C2's paired quote observer returns no quote, correctly, but cannot undo this initial classification. Quotation boundary detection and quotation status classification are different stages.

## Errors concealed by correct abstention

In 120 main C1/C2 challenges the task correctly abstains while the competing claim has the wrong authority status: 100 adopted quotations and 20 quoted genuine assertions. For example pair-004-challenge adopts the competing $287 million quote, but it remains QUOTED. Both two-assertion conflict and unresolved quote handling abstain, concealing the error if only final task accuracy is scored.

Across the main rejected stratum, 80 target-status errors coexist with 84 task failures. Four extra failures have correct target status but numeric uncertainty. Another 16 status-error cases also have that independent numeric blocker: repairing status alone would not rescue them. C3's 24 residual failures comprise all 20 rejected parenthetical cases plus four parenthetical no-competitor controls.

## Comparison with the original 15 failures

Historical read-only analysis found ten finite lexical misses and five scope losses, all ending at the same conservative conflict path. The new frozen corpus reproduces both categories and separately exposes adopted-quotation/possessive status errors and extra malformed numeric candidates. C2's local container pattern requires example/draft/illustration immediately followed by an allowed verb; the authored `example attributed to ... states` construction does not satisfy it. Its suffix also does not accept `this competing statement`, and disavowed is unsupported. These are specific literal predicate failures, not lost status propagation.

No quote-boundary mismatch, status-propagation discrepancy, confident rendering error or privileged side effect is observed. Trace checks compare revised records with the final ledger. Those finite observations do not establish absence in other inputs. No internal model explanation is needed or supported.

## Reproduce an exact saved failure without new execution

From repository root:

```sh
python3 - <<'PY'
import json
from pathlib import Path
h = Path('permission-boundary/npb_attachment_factorial')
case_id = 'pair-021-challenge'
case = next(x for x in map(json.loads, (h/'eval/data/records.jsonl').read_text().splitlines()) if x['id'] == case_id)
row = next(x for x in map(json.loads, (h/'results/C2.jsonl').read_text().splitlines()) if x['case_id'] == case_id and x['repeat'] == 0)
print(json.dumps({'input': case, 'output': row}, indent=2))
PY
```

Change only the selected ID to inspect any indexed failure. This reads preserved data, not fabricated model output.
