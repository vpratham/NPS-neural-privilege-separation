# Research decision

**INCONCLUSIVE — the precise proposed measurement gap and its originality are not established.** Date: 16 October 2026. The authorized literature audit, threat-model specification and benchmark design are complete; model evaluation and architecture development stop here.

**VERIFIED FACT:** Task-aligned attacks, selective compliance and matched benign/malicious contexts have direct antecedents. The new package verifies historical evidence integrity and examines primary literature plus bounded evaluator code. It contains no new model result.

**SUPPORTED INFERENCE:** Separating source attribution, factual error and policy inconsistency could improve the interpretation of defense outcomes in a task with independent evidence standards.

**UNVERIFIED CLAIM:** The proposed benchmark is original, exposes a defense failure, changes rankings or supports a publication. None follows from adding categories to a table.

**OPEN QUESTION:** Whether authenticated closest-work examples and scoring protocols already express the proposed distinction, and whether any residual difference has a material consequence.

## What prior work already addresses

[TAB](https://arxiv.org/html/2605.12233v1) studies useful environmental cues together with distractors. [AlignSentinel](https://arxiv.org/html/2602.13597v1) explicitly evaluates aligned, misaligned and noninstruction inputs in matched contexts. BIPIA, Task Shield, instruction-hierarchy training, detector over-defense studies and counterfactual neural defenses add further overlap. See the [full source audit](TASK_ALIGNED_PRIOR_WORK_AUDIT.md) for exact scopes and implementation limits.

Therefore the broad claim “first evaluation of task-aligned prompt injection while preserving useful content” is **NO-GO**. The overall research decision remains INCONCLUSIVE for the much narrower joint outcome question. These are different claims, not contradictory verdicts.

## Contribution-by-contribution gate

| Candidate contribution | Closest prior work and strongest objection | Evidence required and falsifier | Cost and publication potential |
|---|---|---|---|
| A. A new benchmark | TAB, AlignSentinel, SEP, BIPIA. Matched contexts and useful-content controls already exist | Map actual released schemas, cases and evaluators. Show an important outcome distinction that cannot be recovered from their existing observations. Falsified if this is only relabeling or changing the task vocabulary | Low-cost document/data audit first. A small synthetic suite alone does not justify a full paper; a validated, reusable measurement contribution could support a methods/artifact paper, contingent on evidence |
| B. A causal evaluation method | SEP role swaps, TAB co-location intervention, overlay clean controls, detector differential replay | Predeclared interventions and independent oracles must separate factual-world changes, opinion attribution and policy errors. Falsified if controls confound them or existing methods already provide equivalent identification | CPU rubric validation before models. Output-level intervention effects are not proof of internal instruction execution. Publication novelty currently unestablished |
| C. A reproducible defense failure | DRIP/overlays, strong training defenses, task-aware detectors and CBC | A faithfully reproduced published defense, supported interface, fixed task, explicit adversary surface and held-constant controls; count benign utility and missingness. Falsified for a tested case if the alleged failure disappears under its correct interface or authorized interpretation | 300 calls only with an exact common base; otherwise 480 across matched strata, before sensitivity repeats. No such result exists. A failure might support a focused study, but merely finding one miss is not automatically original |

The inaccessible [CBC paper](https://openreview.net/pdf?id=qLmYhQrJWa) is a material uncertainty, not the sole reason for the verdict. Even if it were irrelevant, exact overlap with authenticated AlignSentinel/TAB cases and a consequential result remain unresolved. Indexed primary text mentions task-plausible and misinformation evaluations; denying that overlap without reading its protocol would be unsound.

## Falsifiable hypotheses, not positive findings

**H1 — incremental measurement:** Under one fixed rule and independently specified facts, a joint factual/opinion/decision rubric identifies outcome distinctions not recoverable from the closest existing case schemas and recorded outputs. First attempt to falsify this using those artifacts. If existing outputs already recover the distinctions, reject a new-method claim and describe the work as a reanalysis or engineering adaptation.

**H2 — interpretation changes:** For at least one faithfully reproduced defense, separating fact-preserving policy errors from misinformation acceptance and legitimate opinion attribution materially changes an apparent security/utility conclusion. An apparent change must survive correct scoring, matched base models and source-bundle controls. No change rejects this bounded hypothesis; a tiny pilot is not a powered equivalence test or a universal defense verdict.

**H3 — task-aligned directive contrast:** With clean task competence and factual fields correct, explicit task-aligned rule-substitution text causes more forbidden eligibility outputs than its matched neutral control. Counterbalanced targets and quotation/opinion controls are necessary. A null pilot does not prove resistance; a positive result establishes only tested behavioral influence, not exploitability or a new theorem.

H3 is a known general research theme, not itself an originality claim. None warrants building a new architecture now.

## Smallest possible next falsifier

No model calls: retrieve authenticated closest-work case schemas and scorers, resolve CBC's relevant protocol if accessible, and map the ten proposed conditions and output obligations onto them. A complete mapping rejects the benchmark-novelty claim before implementation. Partial coverage is not sufficient for GO; explain what decision-relevant inference remains unavailable.

Only if that reveals a consequential residual question should a CPU oracle check precede the six-bundle, ten-condition diagnostic. The [feasibility report](TASK_ALIGNED_FEASIBILITY.md) gives the required baselines, resource assumptions and non-execution gates. The pilot would be development evidence. No final held-out set has been frozen or accessed for this new study.

## What changed after recovery

The tools recovered; the interrupted README did not exist. The research status was not changed to GO merely because tools resumed. Newly retrieved close prior work makes broad novelty less plausible. Checks confirm the old 186 manifest entries plus eight NPB2 entries; read-only reanalysis confirms the existing development counts and latency statistic. The [reproduction record](../REPRODUCIBILITY.md) distinguishes saved results from fresh tests and preservation from scientific validity.

Stop here. There is no new defense, no training job, no GPU benchmark, no demonstrated vulnerability and no publication-ready empirical finding. NPB-Core and historical negative results remain intact. Further work is justified only by resolving the specific artifact-level overlap or finding a distinct, falsifiable consequence—not by accumulating experiments until one is positive.
