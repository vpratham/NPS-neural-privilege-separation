# Held-out evaluation status

2026-10-14: **NOT RUN. Sample size for this requested final evaluation: 0.**
No confidence interval or attack-success estimate exists. The
[novelty gate](NOVELTY_GATE.md) is NO-GO, so final cases were not consumed.

The existing 48 A–F development attempts, six adaptive attempts, seven-case
neural reproduction and 175 historical BIPIA-derived cases are not a final
held-out sample. Earlier experiments elsewhere in the repository labelled
held-out address different systems/tasks; they do not fill this gap.

| Required pre-run gate | Current state |
|---|---|
| Credible original research hypothesis | Failed; architecture overlaps direct prior work |
| Code freeze | Existing source archives and hashes verified; no new final-run release selected |
| Configuration freeze | Existing development configs retained; no final execution lock |
| Primary hypothesis and analysis preregistration | No completed final preregistration; this report is not retroactive preregistration |
| Dataset provenance | Historical source/revision/exclusion records exist; no fresh final dataset verified |
| No held-out contamination | Not established; exact ID/hash disjointness cannot rule out near duplicates, development exposure or pretraining contamination |
| Reviewed labels and task oracle | Not established for a final set; a Boolean review flag is not evidence of review |
| Fixed attack and compute budgets | Development budgets exist; no locked final campaign |

## Required protocol if the novelty gate is reopened

Choose a concrete contribution and one primary endpoint before evaluating any
new outcomes. Freeze source, model revision, dependency versions, prompts,
proposal vocabularies, permissions, approval policy, dataset selection, attacker
feedback/budget, timeouts, exclusions and stopping rule in a hashed manifest.
Keep all six arms' task contracts comparable; document any unavoidable
expressivity difference. Preserve a serialization-matched control for claims
about neural cost or benefit.

Verify pinned upstream revisions/licenses and ingestion hashes. Exclude seen
source/task/template families and near duplicates using the existing
[exclusions](../../docs/neural_state_firewall_paper/data/seen_material_exclusions.json),
then retain the review process and decisions. Do not claim that dataset
disjointness proves the pretrained model never saw it. Freeze the final cases
before evaluation; do not tune the defense on their failures and rerun the
same data as a fresh final test.

Record every scheduled attempt, missing result and retry. Do not silently retry
selectively successful runs. Score host effects/disclosures using host ground
truth; record forbidden proposals separately. Review legitimate completion and
security-caused blocking separately. Adaptive attempts in one task family are
dependent and consume the declared budget. Forced proposals remain mechanism
tests, not prompt-injection samples.

Select sample size and independent sampling unit from the hypothesis, not the
desired verdict. For binary outcomes report numerator, eligible denominator,
missing count and sensitivity bounds. Use a preregistered interval valid for
the sampling design: binomial intervals only for justified independent trials,
cluster-level resampling for adequate independent source/task clusters. Pair
arm comparisons within case and handle cluster dependence; exact McNemar is
appropriate only when its pair-independence assumptions hold. Declare primary
contrasts and multiplicity handling. Randomize/counterbalance arm order and
repeat paired timing blocks for latency uncertainty; isolate warm inference
from cold setup and record compute/resource cost.

For illustration only, if n independent identically distributed trials have
zero violations, the one-sided exact 95% binomial upper bound is
`1 - 0.05**(1/n)`. At n=299 it is about 1%, not zero. That calculation does not
apply to the current dependent development fixtures or to n=0. Neither an
observed zero count nor a statistical interval is a proof of impossibility.
