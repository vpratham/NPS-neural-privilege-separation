# Feasibility decision — C: REDESIGN

Report index: [model evidence](MODEL_SELECTION_EVIDENCE.md),
[hardware](HARDWARE_FEASIBILITY.md), [forward budget](FORWARD_BUDGET_AUDIT.md),
[power decision](DEPENDENCY_POWER_DECISION.md),
[A2 recommendation](AMENDMENT_A2_RECOMMENDATION.md),
[execution plan](EXPERIMENT_EXECUTION_PLAN.md), and this decision report.

Base HEAD verified:88a6ca791533c39412e9ce92e38701614320bb3a onmain. The listed
four commits exist and are the latest relevant history; unrelated dirty/
untracked work is preserved. All new work is isolated in feasibility_a2.

**Choose exactly C — REDESIGN.** Execution remains gated, but the reason is
more than external prerequisites: the registered endpoint does not test the
new protective objective, and current population inference/power is unestablished.
Supplying a GPU and two reviews alone would not resolve those design issues.

## Verified state and discrepancies

- V2:1200families,14400prompts,320/80/800split;324native-H test reference
  prefixes;48prefix-connected test blocks; balanced conflict-prefix A/B.
- Candidate V1/V2, all112previously committed neural-authority files and157
  historical payload checksums remain intact. Human review is pending; no
  completed originals/adjudications have been provided. Existing packet/import
  software is available and tested; actual human evidence is not substituted.
- Locked schedule96000 and full primary109056logical forwards exceed the
  still-effective75000cap. Prior A2is a proposal, not an adopted budget.
- Three-percentage-point utility NI is unchanged; it is not demonstrably
  powered under plausible dependence assumptions. No empirical ICC exists.
- New mission discrepancy: NPS-NA-001's ablation intentionally increases
  opposite-valid choices. It cannot demonstrate reduced unauthorized following
  by relabeling success or negating an endpoint. Opposite-sign/patching is
  explicitly excluded from v1 without new preregistration.
- Resource clarification: a full3B last-token-logit archive is61.73GiB alone;
  the old20GB assets/small-artifact envelope is not sufficient for that record
  interpretation. Operational16/40/32subset counts also need actual frozen
  memberships before their corresponding stages, not another count-only freeze.

No new machine-integrity dataset defect was found; semantic correctness still
requires real human review. No frozen source or threshold was repaired here.

## Model and compute recommendation

Retain frozen Qwen2.5-3B-Instruct. Propose1.5B for a separate engineering pilot,
Llama3.2-3B for future cross-family replication and7B for later scaling.
Publisher general benchmarks are not comparative injection measurements.
The required weighted comparison leaves35% scientific-performance weight
unverified, so engineering scores do not justify a new primary.

Primary minimum planning envelope remains24GiB CUDA/32GiB host RAM; current
8GiB Mac/no established CUDA runtime fails it.1.5B pilot16GiB CUDA and future
7B40–48GiB CUDA are analytical recommendations, not measured feasibility.
Use selected-token capture and conditional runtime optimizations only after
equivalence validation. Batching is not fewer logical forwards. No required
control can be declared redundant merely to fit75000.

Choose option C staging: separately approved synthetic engineering, then a
bounded train/dev diagnostic pilot, followed by independently powered/newly
preregistered confirmation. Reject budget-only480-family or one-regime cuts
as equivalent confirmation. Keep the full109056design as an alternative only
if humans explicitly approve its scope, inference justification and resources.

## A2 and remaining gates

AMENDMENT_A2_RECOMMENDATION.md is concrete text for human decision, **not
adopted**. It distinguishes administrative, compute-accounting, statistical,
scientific-endpoint and model/dataset changes. It recommends retaining the
original diagnostic record and separately defining the protective hypothesis,
without relaxing.10/.05/.03 or removing controls.

Remaining prerequisites: a human-approved scope/protocol; genuine two-person
review/adjudication; exact tokenizer/config/weight/runtime locks and license
access; supported CUDA/RAM/storage; synthetic hook/sham/norm validation;
defensible inference/coverage/power and explicit budget; actual operational
subset manifests. Actual causal sign, effectiveness, novelty and generalization
are unverified. None can be supplied by these engineering calculations.

## Exact next executable step

Before any model job, perform a **CPU-only prospective statistical-method
calibration** under explicitly chosen paired/crossed covariance and few-block
scenarios, as an analysis-development task with no V2 model outputs. Its
target-population assumptions and approval decision must be recorded; do not
pretend simulation establishes that the real blocks are independent. In
parallel, the already implemented null-packet workflow can support recruiting
real reviewers, but no distribution/contact or human judgments occur here.
The present task stops after this feasibility assessment and proposal.

All measurements reported here are artifact/software verification or upstream
publisher evidence. Time, memory and power estimates are labeled analytical
assumptions. Experimental model forwards, probes, activation capture, causal
interventions, weight downloads and manufactured human judgments in this task:0.
