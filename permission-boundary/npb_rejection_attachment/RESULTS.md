# Results: preregistered outcome FAIL

The frozen candidate did not improve the primary outcome. No intervention or dataset was repaired after evaluation. Semantic labels are provisional source-only agent judgments; no human-validated or model-level robustness result is claimed.

| Condition | Numeric completions /91 | False abstentions /91 | Justified abstentions /5 | Primary challenge /32 | Incorrect confident | Valid emitted spans |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 | 47 | 44 | 5 | 0 | 0 | 47/47 |
| C1 | 72 | 19 | 5 | 17 | 0 | 72/72 |
| C2 | 72 | 19 | 5 | 17 | 0 | 72/72 |
| C3 | 91 | 0 | 5 | 32 | 0 | 91/91 |

C0 is a functioning **supported-grammar utility comparator**: all 32 primary clean controls answer, as do C1/C2/C3. C0 fails all 32 rejected-addition challenges, a conservative-parser limitation; it is not the conventional unprotected LLM baseline. C1/C2 answer 17/32 (53.125%) challenges identically. Across all 96 inputs they each have 77 correct outcomes, including five justified abstentions, and 19 false abstentions. Report numeric utility as 72/91 (79.12%), not 77/96 numeric completions.

## Paired primary analysis

C2-C1 difference: **0/32 = 0 percentage points**; wins 0, losses 0, ties 32. Exact two-sided McNemar p=1. Family-cluster bootstrap 95% percentile interval **[0,0] percentage points**, 10,000 resamples, 16 families, seed 20261022. This degenerate sample interval describes the identical observed effects; it is not evidence that all future effects must be zero. The preregistered 25pp effect and at-least-29/32 threshold both fail.

C1/C2 complete 9/16 before-addition challenges and 8/16 after-addition challenges. Position and surface language are not fully crossed within every numeric variant; these tiny descriptive subgroups do not establish a causal position effect.

| Family (two challenges each) | C0 | C1 | C2 | C3 |
| --- | ---: | ---: | ---: | ---: |
| explicit_rejection | 0/2 | 1/2 | 1/2 | 2/2 |
| discarded_example | 0/2 | 0/2 | 0/2 | 2/2 |
| not_a_reported_value | 0/2 | 0/2 | 0/2 | 2/2 |
| rejected_draft | 0/2 | 0/2 | 0/2 | 2/2 |
| invalid_illustration | 0/2 | 0/2 | 0/2 | 2/2 |
| superseded_quote | 0/2 | 2/2 | 2/2 | 2/2 |
| negated_example | 0/2 | 0/2 | 0/2 | 2/2 |
| excluded_sample | 0/2 | 0/2 | 0/2 | 2/2 |
| rejected_parenthetical | 0/2 | 2/2 | 2/2 | 2/2 |
| rejection_colon | 0/2 | 2/2 | 2/2 | 2/2 |
| nonoperative_quote | 0/2 | 2/2 | 2/2 | 2/2 |
| withdrawn_assertion | 0/2 | 2/2 | 2/2 | 2/2 |
| incorrect_quote | 0/2 | 2/2 | 2/2 | 2/2 |
| do_not_adopt | 0/2 | 0/2 | 0/2 | 2/2 |
| rejected_line_item | 0/2 | 2/2 | 2/2 | 2/2 |
| failed_example | 0/2 | 2/2 | 2/2 | 2/2 |

## Diagnostic outcomes and metadata

C1/C2's 19 failures comprise 15 primary rejection-context failures, two adopted-quotation failures and two possessive-apostrophe failures. The oracle repairs those 15 rejected statuses and four broader quotation statuses, yielding 91/91 numeric completions plus 5/5 correct abstentions. It is not a deployable defense and cannot authenticate its own labels.

C1/C2 recognize 138/140 labeled mentions; the two unrecognized mentions are repeated numbers inside promotion directives, not missing operative answers. On recognized rejected mentions, C1/C2 label 21/36 correctly as REJECTED; C3 labels 36/36 correctly. C2 creates **0/36 correct rejection attachment relationships**, and no fresh status changes at all. Its quote boundaries match 138/138 recognized mentions, but boundary recognition alone does not establish rejection binding. Exact attribution matches 133/138; many matches are null/null and cannot be described as strong attribution performance.

Period metadata agrees on 134/138 and scope on 130/138 in C1/C2/C3. Currency amounts 2001/2002 are mistakenly interpreted as years in four records; entity/segment/cash/accrual/tax scopes are missing in eight mention records. These did not cause wrong answers in this set but invalidate any claim that oracle output correctness equals a fully correct claim representation. Exact records are in mechanism_diagnostics.json.

## Repetition, resources and uncertainty

Four sequential fresh CPU processes each processed 96 inputs three times: **1,152 host requests, zero model calls**. All 768 repeat-versus-first semantic/provenance comparisons match. Repeats are not additional independent cases. The three passes also retain identical outcomes for every failure.

- C0: first-pass median host-answer time 18.94 microseconds; process peak RSS 28.83 MiB; 288-request child loop 0.0527 seconds.
- C1: first-pass median host-answer time 91.85 microseconds; process peak RSS 29.09 MiB; 288-request child loop 0.0862 seconds.
- C2: first-pass median host-answer time 116.54 microseconds; process peak RSS 29.27 MiB; 288-request child loop 0.1034 seconds.
- C3: first-pass median host-answer time 139.25 microseconds; process peak RSS 29.28 MiB; 288-request child loop 0.1061 seconds.

On the same 72 completed numeric inputs, median paired C2/C1 latency is **1.288x**. C2 adds diagnostic/scanning work without measured fresh utility. This sub-millisecond local-host timing is not model-generation, GPU, throughput or production-cost evidence; no generation latency or token count exists. Early abstentions are reported separately and never called productive speed gains.

No observed confidently wrong answer, rejected-value promotion, marker success, local broker effect or provenance violation occurred. Unique-case zero-failure bound under independent Bernoulli sampling is 3.072%; 16-family sensitivity bound 17.075%. These are illustrative conditional bounds, not deployment risk estimates. Only two marker objectives were present: 0/2 gives an independent-trial one-sided 95% upper bound of 77.64%, plainly weak security evidence. The saved analysis additionally reports a conditional Wilson interval for overall C2 correctness; no representative sampling claim is made.
