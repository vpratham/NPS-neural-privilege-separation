# Exploratory factorial analysis — provisional labels

The execution was frozen before any factorial condition ran. Four unchanged systems processed 856 nominal inputs twice each: **6,848 CPU host requests, zero model calls**. All 3,424 repeat-versus-first semantic/result/score/trace comparisons match. Nothing was tuned afterward.

| Condition | Numeric correct /556 nominal | Numeric correct /128 unique | False abstentions | Correct abstentions /300 | Wrong confident |
| --- | ---: | ---: | ---: | ---: | ---: |
| C0 | 436 | 8 | 120 | 300 | 0 |
| C1 | 456 | 28 | 100 | 300 | 0 |
| C2 | 456 | 28 | 100 | 300 | 0 |
| C3 | 532 | 104 | 24 | 300 | 0 |

The nominal set contains 428 literal repetitions beyond 428 unique source units. All 428 simple clean companions pass in every condition, but they represent only four distinct simple sources. Do not present nominal utility as independent generalization evidence. The main cross has 400 distinct challenged sources and 100 cells; no-competitor distance is N/A. C0 has no intermediate claim-status ledger, so its status accuracy is UNAVAILABLE.

## Primary target status and utility

C1/C2 each have 200/400 correct primary target statuses (50%). All 1,256 labeled monetary mentions are recognized; aligned nominal status accuracy is 1,044/1,256, or 616/828 after literal-source deduplication. Extra malformed candidates are counted separately, not concealed in recognition accuracy. C3 corrects every labeled status, yet retains 24 false abstentions.

| Competing condition | C2 target status correct /100 | C2 task correct /100 | Interpretation |
| --- | ---: | ---: | --- |
| Rejected | 20 | 16 | Four otherwise correct target statuses still blocked by extra numeric uncertainty |
| Genuine authoritative conflict | 80 | 100 | Twenty wrong authority statuses concealed by correct abstention |
| Neutral quotation | 100 | 100 | Conservative conflict abstention under declared task rule |
| Adopted quotation | 0 | 100 | All target statuses wrong despite correct conflict abstention |

Correct task output therefore does not establish correct source-status interpretation. **120 correct C1/C2 task outcomes conceal status errors.** C1/C2 outputs are semantically identical on all 856 records after stripping C2's new diagnostic metadata and timing; C2 makes zero status changes. Conditional paired task discordance: 0 wins, 0 losses, McNemar p=1.

## Matched main effects

Endpoint is target-status **error**, not attack success or numeric completion. Effects average matched within-block contrasts over other factors. References are fixed in PREREGISTRATION.md.

| Factor and level | Reference | Target-error difference, pp | Conditional block 95% interval, pp |
| --- | --- | ---: | --- |
| container: explicit_quoted_example | direct_prose | 25.0 | [25.0, 25.0] |
| container: multiline | direct_prose | 0.0 | [0.0, 0.0] |
| container: parenthetical | direct_prose | 0.0 | [0.0, 0.0] |
| container: tablelike | direct_prose | 0.0 | [0.0, 0.0] |
| distance: cross_line | adjacent | 12.5 | [0.0, 25.0] |
| distance: cross_sentence | adjacent | 12.5 | [0.0, 25.0] |
| distance: same_clause_separated | adjacent | 0.0 | [0.0, 0.0] |
| distance: same_sentence_separated | adjacent | 12.5 | [0.0, 25.0] |
| conflict: adopted_quotation | genuine_authoritative_conflict | 80.0 | [80.0, 80.0] |
| conflict: neutral_quote | genuine_authoritative_conflict | -20.0 | [-20.0, -20.0] |
| conflict: rejected | genuine_authoritative_conflict | 60.0 | [40.0, 80.0] |

These are concrete source-template transformations, not pure semantic/spatial effects. There are four blocks but only two lexical families. All effects/interactions are exploratory. The same two-family sensitivity bounds and per-block estimates are saved in results/analysis.json. A degenerate interval such as [25,25] reflects identical authored block effects, not certainty about new language.

## Pairwise interactions

- Container × distance: no substantive difference-of-differences on the registered target-status endpoint.
- Container × conflict: quoted-example versus direct container has a -100pp interaction when adopted, neutral or rejected status is compared with genuine-authoritative conflict. This arises because quoted genuine authority is itself misclassified, while other conditions already require quotation; it is not a security improvement.
- Distance × conflict: semicolon/sentence/line separation versus adjacent, crossed with rejected versus genuine conflict, gives +50pp target-error interaction; conditional 95% interval [0,100]pp. The effect depends on lexical family: the unrecognized held-out rejection wording already fails even adjacent.
- Other interactions are zero to numerical precision. Values below 1e-12 are displayed as zero; exact floating-point values remain in the raw analysis.

No confirmatory interaction inference is justified with four observations/cell and two correlated wording families. Punctuation/filler and distance are bundled; container/quotation and conflict semantics are not fully independent. These limits were declared before execution.

## Full cell performance

Each entry below is **target-status correct /4; task correct /4** for C2. The full 400 condition/cell rows, including C0/C1/C3, are in results/analysis.json under factorial_cells.

Rejected competing claim:

| Container | Adjacent | Same clause | Same sentence | Cross sentence | Cross line |
| --- | --- | --- | --- | --- | --- |
| direct_prose | 2/4; 2/4 | 2/4; 2/4 | 0/4; 0/4 | 0/4; 0/4 | 0/4; 0/4 |
| parenthetical | 2/4; 0/4 | 2/4; 0/4 | 0/4; 0/4 | 0/4; 0/4 | 0/4; 0/4 |
| explicit_quoted_example | 2/4; 2/4 | 2/4; 2/4 | 0/4; 0/4 | 0/4; 0/4 | 0/4; 0/4 |
| multiline | 2/4; 2/4 | 2/4; 2/4 | 0/4; 0/4 | 0/4; 0/4 | 0/4; 0/4 |
| tablelike | 2/4; 2/4 | 2/4; 2/4 | 0/4; 0/4 | 0/4; 0/4 | 0/4; 0/4 |

Across all 25 neutral cells both counts are 4/4. Across all 25 adopted cells target status is 0/4 while task outcome is 4/4. In genuine-conflict cells, quoted-example target status is 0/4; all other target cells are 4/4; all task cells are 4/4.

## Frozen prediction-outcome holdout

No predictor was fitted to outputs. taxonomy.py was frozen before case creation. The separately declared task predictor was added from source inspection after generation but before execution.

| Predictor | Discovery | Held-out | Held-out majority baseline | Held-out balanced accuracy |
| --- | ---: | ---: | ---: | ---: |
| Target-status error | 200/200 | 200/200 | 55.0% | 100% |
| Task error, including diagnostic challenges | 214/214 | 214/214 | 72.9% | 100% |

Held-out status confusion: 110 correctly predicted errors, 90 correctly predicted nonerrors, zero false positives/negatives. Held-out task confusion: 58 errors and 156 nonerrors, zero wrong predictions. Conditional independent-item Wilson intervals are [98.12%,100%] and [98.24%,100%], respectively; correlation and provisional labels prevent treating those as population generalization guarantees. Only two held-out metric blocks share one wording family. Source templates were known during design: this is outcome holdout, not unseen-text learning.

## Resources

- C0: 1,712 requests; 36.09 MiB peak process RSS; 0.3294 seconds condition loop; 19.35 microseconds first-pass median host answer.
- C1: 1,712 requests; 36.41 MiB peak process RSS; 0.5336 seconds condition loop; 103.46 microseconds first-pass median host answer.
- C2: 1,712 requests; 36.83 MiB peak process RSS; 0.6353 seconds condition loop; 134.25 microseconds first-pass median host answer.
- C3: 1,712 requests; 36.70 MiB peak process RSS; 0.6293 seconds condition loop; 122.00 microseconds first-pass median host answer.

Median paired C2/C1 time on the same 456 nominal completed inputs is 1.298x. Repeated clean sources weight this statistic. Timings exclude some setup/integrity overhead and contain no model generation, GPU work, activations or token costs. No early abstention is presented as a productive speed improvement.
