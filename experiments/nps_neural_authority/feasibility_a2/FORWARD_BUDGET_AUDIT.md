# Forward-budget audit

Verified V2 has1200families/14400prompts, with320/80/800families per split.
The ten conditions remain baseline, sham, authority ablation, five random
directions, shuffled-label direction and content direction. No control is
removed. Counts below are proposed workloads, not executed model calls.

| Stage | Logical-forward calculation | Count |
| --- | --- | ---: |
| Train capture |320×4 original conflict views|1280|
| Dev |80×12×10|9600|
| Engineering smoke cap |retained cap|256|
| Locked primary |800×12×10|96000|
| Repeats |40×12×4|1920|
| Total primary |sum|109056|

The old8-view budget73216 was correct; A1 added option mirrors without raising
the effective75000cap. A110000cap remains only proposed (944reserve).
Secondary free generation is1920requests and up to30720full-prefix steps,
separate from primary. Do not silently omit mirrors or count batches as one
logical evaluation.

## Repetition and legitimate reuse

The reproducible inventory in calculate.py reads hashes/relationships only:

| Split |Full prompts/unique full messages|Original conflict rows/unique C character prefixes|
| --- | ---: | ---: |
|Train|3840/3840|1280/1176|
|Dev|960/960|320/294|
|Test|9600/9600|3200/2324|

No full-prompt output memoization saving exists. At most104training physical
capture calls could be avoided if identical actual token prefixes/positions
and deterministic states are first verified. Retain all family fitting weights;
do not count duplicate features as independent evidence. Logical requests stay
1280; a conditional physical-call ledger might become108952 overall, still
above75000. No such optimization was implemented or approved here.

All native utility prefixes match their family conflict-H prefix; only half
the mapped ones do because a changed R sometimes precedes C. Utility twins
and option mirrors repeat their C context, but later facts/options differ.
Equal C states never imply equal final logits. H/L mapped selector differences
and native role/position differences also invalidate indiscriminate sharing.
These counts concern reference characters, not verified token-state identity.

Capturing all three candidate layers in one training pass and collecting dev
baseline features inside its baseline call are **already in the ledger**.
Authority selection requires3layers×4regularizations=12small CPU fits; content
selection adds4 and the fixed shuffled control1. These17fits reuse features,
not17additional sets of model forwards. No probe was fitted now. Layer choice
remains dev minimum AUROC, not a cheaper-layer or favorable-effect search.

## Optimize work without changing the scientific comparison

- Cache immutable model-independent preprocessing/tokenization only after
  exact tokenizer validation. Bind identities to model/tokenizer/source hashes.
- Save selected vectors; evaluate one model at a time, inference-mode only.
- Compute only necessary final-position output projection if supported and
  synthetic equivalence passes; retain unrestricted-vocabulary choice.
- Batching changes runtime/memory, not logical forwards. It conflicts with
  frozen batch1/no-padding and requires prospective approval plus shape,
  numerical and token-equivalence checks; no silent adoption.
- Baseline/sham are not automatically redundant: actual sham execution tests
  instrumentation. Five random controls and shuffled/content controls answer
  different confound questions. Keep every required condition and denominator.
- Dev screening may stop an invalid/uninformative pilot before test; it cannot
  select a favorable sign/site on test or drop failing test cases.

A possible future common-subgraph engine computes unchanged lower layers once
per full input, then independently recomputes each branch after intervention.
In an ideal equal-cost36-layer model, sharing through output layers8/17/26
saves22.5%/45%/67.5% of ten-condition block FLOPs. These are upper-level
arithmetic scenarios, not wall-time gains; embedding/head costs differ. Do not
choose the site for cost instead of the registered probe criterion.
The engine changes execution method and needs a separate equivalence review.
It still represents ten logical evaluations. Earlier unchanged nodes may be
shared; downstream states/KVs affected by a changed C state may not. Retain
use_cache=False/no past KVs unless a new runtime protocol is approved. No
cache/DAG code or neural smoke is executed in this planning task.

## Three alternatives and their scientific status

| Option | Proposed logical primary cost | Statistical/scientific consequence |
| --- | ---: | --- |
|A: full existing diagnostic|109056; proposed110000cap|Preserves all controls, but inference and endpoint mismatch remain unresolved|
|B:480test families, proportional block quotas|70656|Changes membership/estimand precision; under assumed block rho.10/v.05 utility power falls to.218; not justified as equivalent confirmation|
|B sensitivity: one regime only|54656|Changes cross-regime claim/endpoints/multiplicity; not an optimization of the registered design|
|C: train/dev diagnostic pilot plus later independent confirmation|11904pilot|1280capture+9600dev+256smoke+768dev repeats; all ten conditions retained; no locked-test calls; descriptive only|

A hypothetical480subset would need a new prospective manifest and sampling
justification; no subset is selected here. There is currently **no statistically
justified reduced design supporting the original full claim**. Reject the
budget-only reduction rather than manufacture power. Option C is recommended:
first separately authorize at most256non-evaluation engineering requests on
1.5B, then an explicitly registered3B train/dev diagnostic pilot if gates pass.
The1.5B budget is separate, cannot replace3B evidence, and is not automatically
authorized by the original optional-replication provision.

Use HARDWARE_FEASIBILITY.md for conditional rates: at the assumed3B24GiB
profile the full plan is9.69–40.16GPU-hours, the480-family option6.28–26.02,
the one-regime option4.86–20.13, and the pilot1.06–4.38hours forT256–1024.
These omit overhead and use unmeasured rates, not actual costs. The separate
1.5B256-request synthetic stage is about1.7–7.1minutes at the assumed16GiB
profile, excluding weight loading/setup. No provider billing is verified.
Subsequent confirmation must be independently powered and budgeted; no cap
is raised by this document. Actual model forwards in this task:0.
