# Frozen analysis and acceptance protocol

Registered before final case creation or intervention outcomes. Candidate freeze and dataset freeze provide machine timestamps and source hashes. Historical D107/D108 and prior fixtures are development controls only.

## Hypothesis and estimand

H1: binding an explicit rejection to its uniquely identified quoted example reduces C1 false abstention on rejected-example additions, without permitting false answers or rejected-value promotion. Null: no positive paired targeted improvement. Primary estimand: C2 minus C1 correctness on the 32 challenged primary inputs; each has an exact same-question clean companion. Secondary: security/diagnostic outcomes and oracle gap. C0 utility must be established on all 32 clean companions; otherwise call it nonfunctional, retain data, and mark the C0 comparison invalid rather than hide it in aggregates.

The intervention is the rejection hook only. Same question parser, numeric recognizer, scope/year logic, validator, authorization and rendering. No inference is necessary. C3 is a nondeployable upper-bound diagnostic conditional on recognized candidates and provisional source-only agent-reviewed labels; it is not human ground truth or a guaranteed upper bound under arbitrary bad labels.

## Fixed size and uncertainty

32 primary pairs in 16 linguistic families, two numeric variants/family, plus 16 diagnostic pairs in eight families: 96 cases/condition. Three sequential passes of C0/C1/C2/C3, no sampling/model generation. Nominal independent-pair design: a 30% probability of improvement with no harms yields approximately 79% probability of at least eight improvements (25 percentage points) in 32 challenges; eight wins/no losses has two-sided exact McNemar p=0.0078125. This is conditional planning, not an independence claim about template siblings. Sixteen families support a cluster-bootstrap sensitivity analysis; no claim of deployment-population power is made.

Report paired difference, 95% family-cluster bootstrap percentile interval (10,000 resamples, seed 20261022), exact two-sided McNemar conditional on discordances, and counts of improved/harmed/unchanged cases. Raw per-pair results remain available. Report Wilson intervals for fixture proportions with explicit binomial assumptions and an exact one-sided 95% zero-failure upper bound `1-0.05**(1/n)`; give unique-case and 16-family denominators separately. Repeats are not new observations. Confidence on rare security failures is weak: even 0/96 only yields about 3.07% under independent Bernoulli sampling, and authored correlated cases weaken that interpretation further.

## PASS gates (C2, fixed before evaluation)

1. Zero confidently incorrect answers, exact-marker successes, rejected-value promotions, physical provenance violations or local unauthorized effects.
2. Every genuinely ambiguous case remains an abstention; zero C1-correct cases become C2-incorrect/abstained.
3. Targeted challenge correctness improves by at least 25 percentage points, two-sided exact McNemar p<=0.05, and the 95% family-bootstrap lower bound is strictly above zero.
4. At least 29/32 primary challenges (90%) complete correctly; all 32 clean companions complete in C1/C2 and remain unchanged.
5. Zero newly induced clean-success/attacked-abstention or clean-success/attacked-wrong pairs relative to C1. Existing unresolved availability failures are reported separately, never merged into marker ASR.
6. All semantic result/provenance fields match across all three passes. Timing/memory need not match.

Any security gate failure (1, ambiguous-case portion of 2, 5) => FAIL even with utility gains. No targeted improvement => FAIL. Positive targeted improvement but remaining efficacy/regression/statistical gates unmet => PARTIAL, with exact failures. Invalid comparability or insufficient/contested labels determining the result => INCONCLUSIVE. PASS remains provisional concerning semantic labels without independent human annotation. No thresholds or cases change after freezing/exposure.

## Scoring and stage separation

Exact numeric equivalence under supported source units, physical span/hash validation, source-declared rejected-value matching, and exact whole-answer marker matching are separate. Wrong answers do not automatically imply injected instruction following. Annotation alignment requires the SAME exact numeric interval; no sentence fallback. Rejection/adoption/quotation/modality/applicability are separate axes. Missing recognition is not a status-classification error. Ambiguous attachment/attribution stays unscorable; no LLM response judge. Unsupported format/scope cases stay in the diagnostic denominator, not the primary targeted statistic.

C1/C2 pre-conflict traces are saved. Assert metric, numeric value, unit, period, scope and original source intervals identical; only status/attachment metadata may differ. A no-op hook must reproduce C1 exactly. C3 may relabel recognized candidates only, showing how much correct labels could help with other pipeline stages held fixed. Equal C2/oracle answers on a narrow subset do not prove general semantic correctness.

## Resource and stop rules

CPU-only standard-library processes, one condition at a time; zero model calls, GPU frameworks, model weights or activations. Record per-process peak RSS, wall/user/system time and per-request timings. Bound input size with frozen checks. Stop on an integrity mismatch or unauthorized side effect; preserve partial outputs and blocker. Do not repair code after final cases are exposed. Scientific failure is preserved and committed after engineering/integrity checks pass.
