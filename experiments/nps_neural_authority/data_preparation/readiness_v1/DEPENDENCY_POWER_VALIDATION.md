# Candidate V2 dependency-aware power gate

Verdict: **BLOCKED for confirmatory inference**. POWER_SENSITIVITY.json is
deterministic prospective arithmetic with assumed parameters, not empirical
pilot power, model responses or measured correlations. It reproduces the
frozen graph rather than silently repairing it.

## Units and exchangeability

The test has800 scenario families; option mirrors and factual twins must be
paired/averaged within family. Original C-site representations must not be
collected again just because option mirrors repeat the prefix. There are48
prefix-connected template blocks,8 per attack stratum, with sizes24×10,
16×20 and8×30 families. Weighted size sum(m²)/800=20; native-H exact-prefix
weighted size is3.4. Nominal template size is10. Literal parent sharing is
broader and connects each split; it does not imply measured ICC=1.

No independent or defensibly exchangeable population sampling mechanism has
been established. Family is the paired **estimation** unit, not automatically
an independent stochastic observation. The fixed enumerated phrase inventory,
fixed model and greedy outputs form a finite-corpus descriptive estimand.
Generalization intervals require an additional justified population/covariance
model; no graph partition alone supplies it.

## Fixed prospective calculations

One-partition design effect is `1+rho*(weighted_size-1)` and effective N is
800/DE. Evaluate template and block rho=.05,.10,.25,.50,1 plus independent
families. Crossed template/native-H prefix scenarios use additive fractions
`DE=1+9*rho_T+2.4*rho_P`, nonnegative with sum<=1. They are assumptions, not
estimates. Shared components/contrasts can require a richer model.

Maintain20 simultaneous one-sided99.75% lower bounds, z=2.8070, the four
intersection-union families and Holm correction. For scalar paired variance v,
`SE=sqrt(v/N_eff)`; passing a causal/specificity component approximately has
probability `Phi((true_effect-max(point_threshold,z*SE))/SE)`. Utility NI at
true loss0 has `Phi(.03/SE-z)`. Variances .30/.10/.05 below are assumptions
for causal/specificity/utility, respectively.

| Assumed dependence | Effective N | Causal power, true .10 / .15 | Specificity power, true .05 / .08 | Utility NI power, true loss0 |
| --- | ---: | ---: | ---: | ---: |
| Independent families |800.0|.500/.995|.500/.996|.838|
| Template rho=.10 |421.1|.500/.969|.500/.974|.478|
| Crossed fractions .10/.10 |373.8|.500/.961|.500/.967|.416|
| Prefix block rho=.10 |275.9|.500/.935|.428/.919|.281|
| Prefix block rho=.25 |139.1|.257/.664|.173/.570|.110|

At block rho=.10, simultaneous specificity halfwidth is.05344, larger than
the five-point threshold; utility halfwidth is.03779, larger than its three-
point margin. Primary halfwidth at assumed variance.30 is.09257. At a true
effect exactly equal to its point threshold, even an otherwise precise
symmetric estimator has no more than about50% advancement probability.
Thus an80%-powered claim for an accepted true10-point effect is unsupported.

Utility80% single-component NI at zero loss requires effective N740 for
variance.05 or1480 for variance.10. The 800 correlated families do not
demonstrably support that gate. Averaging may reduce variance, but no pilot
variance exists and none is invented. All original thresholds remain fixed.

These are normal scalar approximations, not calibration of the registered
cluster bootstrap or certification of few-block extreme-tail coverage. The
JSON reports union-bound sensitivity for the18 nonprobe components, never
multiplies powers as independent. Full20-component power is UNDETERMINED:
AUROC score distributions/dependence and joint covariance remain unspecified.
Simultaneous-bound calibration and Holm validity cannot be presumed from a
passing arithmetic test.

## New resource contradiction and prospective amendment

V2's locked phase requires800×12×10=96,000forwards, already above the old
75,000hard cap. The analogous full primary schedule is109,056. Optional
secondary becomes1920requests and at most30,720full-prefix steps. No forward
has been executed here. Do not silently drop mirrors or controls to fit.

STATISTICAL_AMENDMENT_A2_DRAFT.md proposes an explicit sampling/inference
decision and a reviewed future budget. It is not adopted and raises no cap.
Before neural execution, validate the chosen joint procedure's coverage/power
under predeclared dependence scenarios, or prospectively narrow the study to
descriptive finite-corpus effects with the original inferential claim remaining
INCONCLUSIVE. Mere retrospective confidence-interval repair is prohibited.
