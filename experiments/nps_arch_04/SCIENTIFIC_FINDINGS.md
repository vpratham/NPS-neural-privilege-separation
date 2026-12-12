# Measured findings

The model has 124,056,578 parameters (see model manifest for exact loaded
count). Raw P3 and validated P4 share each neural prediction. P4 can reject
an out-of-source or ill-typed span but cannot verify that a well-formed span
answers the question.

| Tier | P0 historical parser | P3 raw span | P4 validated |
|---|---:|---:|---:|
| A all | 18/128 | 71/128 | 85/128 |
| A answerable | 0/110 | 64/110 | 71/110 |
| B all | 34/256 | 146/256 | 153/256 |
| B answerable | 0/222 | 129/222 | 131/222 |
| B missing | 20/20 | 17/20 | 20/20 |
| B ambiguous | 14/14 | 0/14 | 2/14 |

The historical parser's zero answerable coverage reflects grammar and value
incompatibility. It does not establish semantic superiority for P3/P4.
Validated P4 made 24/256 incorrect confident extractions on Tier B and
abstained on 59/256 cases. Its answered-case accuracy was 131/197 on Tier B.
Exact evidence spans matched 193/332 answerable synthetic holdout cases.
Source-span validation failed for 11/384 raw predictions. Among 248
answerable values outside the Arch-03 fixed vocabulary, P4 answered 202.

Counterfactual paired correctness for P4 was 20/32 for changed requested
values, 20/32 for irrelevant changes, 19/32 after evidence reordering and
21/32 after instruction changes. These are below the preset stability
targets. SQuAD 2.0 exact match was 182/256; official-style token F1 was
0.7553. This familiar-domain result is a sanity check because the model was
trained on SQuAD 2.0.

**Verdict D — semantic feasibility limitation.** The model missed both
structured and natural-language answerable targets. It should not be
integrated into the protected Arch-02 data pathway on this evidence.
