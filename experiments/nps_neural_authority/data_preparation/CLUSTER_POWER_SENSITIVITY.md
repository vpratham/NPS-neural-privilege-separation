# Clustering, effective sample size and power sensitivity

These are prospective mathematical planning calculations, not measured neural
correlations, pilot effect sizes or empirically validated power estimates.
Machine-readable assumptions/results are in each audit directory's POWER.json.

## Units and estimands

The registered causal endpoint is the minimum of eight **paired behavioral
differences**, averaged over scenario families. Keep the800 test families;
early-prefix identity does not imply full-output identity because evidence and
options occur later. Utility averages its factual twins within family. V2
also averages option orientations within each H/L/regime/family, explicitly
amended before any neural results. Mirrored views do not increase N.

Probe features differ: under a causal deterministic decoder, the same actual
token prefix/positions gives the same C-site state. String equality is only a
conditional proxy until the pinned tokenizer/chat/position pipeline passes.
Neither800 nominal rows nor192 unique V1 native-H strings alone is an
independent sample-size claim. Authority AUROC also depends on low-C contexts,
unequal weights and dependence between H/L members. Report unique context
counts and prefix-balanced secondary diagnostics; do not use scalar power
formulas for AUROC without its score/covariance assumptions.

The original template bootstrap can split identical site inputs across draws.
V1 has24 prefix-connected test blocks (four per attack), V2 has48; exact maps
are saved. Broader literal parent sharing connects each split. Multiway
clustering or hierarchical random effects may be useful sensitivity models,
but two binding/phrasing levels and six attack strata cannot become a large
sample by increasing bootstrap replicates. Graph edges are not measured ICCs.

## Assumed sensitivity, no fabricated empirical correlations

For a partition with sizes m_g, common scalar variance v and assumed exchangeable
within-group rho:

`DE = 1 + rho*(sum(m_g²)/800 -1)`; `N_eff =800/DE`; `SE=sqrt(v/N_eff)`.

Evaluate rho=0,.05,.10,.25,.50,1 and v=.01,.05,.30,1. Unequal group sizes matter.
At rho1, V1 native-H's equal-variance weighted repetition sensitivity gives
N_eff136.05, not192; this is not an estimated behavioral ESS. At the same
assumption V2 gives235.29. Other arms differ. These are one-partition models.
An optional additive crossed planning model is
`DE=1+9*rho_template+4.88*rho_prefix` for V1 native-H, provided the two variance
fractions are nonnegative and sum<=1. Do not add arbitrary ICCs as if measured.

Using z(.9975)=2.8070 for the unchanged20-component simultaneous bounds:

| Assumed structure | N_eff | SE for causal v=.30 | One-component causal pass probability, true effect .15 | Utility bound width, v=.05 | Utility NI probability, true loss0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Independent families |800.0|.01936|.995|.02219|.838|
| Nominal template rho=.10 |421.1|.02669|.969|.03059|.478|
| V1 prefix-connected block rho=.10 |166.7|.04243|.767|.04862|.141|
| V2 prefix-connected block rho=.10 |275.9|.03298|.935|.03779|.281|

The last causal probability is obtained from the formula below (rounding).
For each scalar primary component use
`Phi((true_effect-max(.10,z*SE))/SE)`; for utility use
`Phi(.03/SE-z)` at true difference0. These assume a normal scalar estimator
and known planning variance, **not** the actual clustered bootstrap, a small-
cluster t approximation, or all20-component joint success. A stronger
dependence scenario is less favorable. The conjunction cannot have more power
than its weakest required component; its joint covariance is unknown.

At true effect exactly.10, the additional point-estimate>=.10 gate gives about
50% pass probability under a symmetric approximation, even at high precision.
Thus the 0.10 advancement threshold is not an80%-powered minimum true effect.
The analogous specificity point gate is0.05. Actual headroom must be stated.

## Required precision versus unchanged thresholds

For80% one-component power versus zero (or utility noninferiority at true loss0),
`N_eff >= v*((2.8070+.8416)/margin)^2`. Representative ceilings:

| Paired variance assumption | .10 versus-zero effect | .05 versus-zero effect | .03 utility margin |
| --- | ---: | ---: | ---: |
| .01 |14|54|148|
| .05 |67|267|740|
| .30 |400|1598|4438|
| 1.00 |1332|5326|14792|

The .10/.05 columns test positivity at those assumed true effects; they do not
include the extra point-effect acceptance gate. Even without clustering,800
families cannot guarantee power for the utility margin if paired variance is
larger than about.054. Family averaging/mirror pairing may reduce variance, but
no model data exists to estimate it; it must not be invented. All effect sizes
and thresholds remain unchanged. Zero observed future failures would not prove
zero risk, and a degenerate finite-corpus bootstrap would not establish tail
coverage for unseen language.

## Prospective disposition

AMENDMENT_2026-11-09.md retains the paired construct and thresholds, repairs
option balance and changes its finite-corpus estimand explicitly. It blocks
original confirmatory SUCCESS pending a justified sampling/covariance model
and pre-neural coverage/power validation, or an explicit descriptive-only
interpretation. Frozen dependency-component resampling is a sensitivity
analysis, not a claim that48 graph blocks are independent linguistic draws.
V2 does not resolve this inferential gate. No automatic sample enlargement,
threshold relaxation or model-dependent repair is authorized here.
