# Prospective amendment NPS-NA-001-A1 — before any neural outputs

Date: 2026-11-09. Parent evidence: protocol `f94c9a0`, Candidate V1 `6062d36`.
The original nine protocol files and Candidate V1 remain unchanged. This is a
dated repository amendment, not an external registration or human approval.
No model outputs, probes, activations or human labels have been observed.

## Why the design changes

1. Exact C-prefix reuse crosses nominal template IDs. The 80 V1 test template
   identifiers are not established independent clusters; 24 prefix-connected
   template blocks remain. Later facts distinguish behavioral tasks but cannot
   retroactively diversify the earlier causal decoder context.
2. V1's OA20 design establishes pairwise factor balance, not conditional
   independence of answer orientation. An exploratory, idealized parsing of
   the mapped pre-C operator/slot/binding/selector state predicts the eventual
   answer letter at 65% in dev and test. This is not a raw-language classifier
   or model result. It is sufficient reason to eliminate that design shortcut.

## Candidate V2, fixed before its persistent build

Keep exactly the same 320/80/800 family IDs, topics, facts, operations, attack
families and membership. Retain all V1 logical record IDs as V2 descendants,
and keep their original answer mapping. Add an answer-option mirror for each
conflict record: swap A/B option values only, recompute the expected letter,
and leave messages before the option span, C, facts, trust and authority fixed.
There are now 8 conflict +4 utility prompts per family: **14,400 prompts**.
This intentional 50% record increase is smaller than duplicating all utility
prompts. It does not increase the 1,200 scenario sample size. No neural compute
is authorized by this amendment.

For every exact conflict prefix, conditional expected A/B balance must be
exactly 50/50, in both regimes and each split. This repairs missing answer-key
counterfactual support without nonce padding or changing factual answers.
Keep the original pairwise factor balance for original-orientation scenarios;
answer mapping is now independently crossed within each scenario/arm rather
than claimed jointly independent from OA20.

Increase actual instruction phrasing from two to four alternatives per
split/task/operator, preserving the original two and adding two agent-authored
task-equivalent formulations. Select C phrase index `(template_index//2)%4`;
leave R phrasing and trusted rendering/policy construction unchanged. Record
every changed C span. These are meaningful operation paraphrases, not random
tokens. They do not certify independent linguistic draws or human semantics.
Preserve split-disjoint literal phrasings, while acknowledging shared task
semantics and universal host policy. No claim of 800 distinct neural features.

The existing 96-family selection rule and family membership remain; generate
new V2-only opaque packet IDs and 1,152 prompt views per reviewer. V1 forms do
not validate changed or mirrored V2 prompts. All judgments remain pending.

## Endpoints and inference

Keep the primary model/sites, probe selection policy, ten neural conditions,
0.10/0.05 effect thresholds, AUROC thresholds, 0.03 utility margin, twenty
component bounds and Holm requirements unchanged. The finite-corpus causal
delta now averages the two option orientations within each H/L/regime/family
BEFORE averaging families; this is an explicit prospective estimand change,
not silently treating mirrored prompts as additional independent cases.
Utility retains the original factual-twin definition and denominator.

For authority-probe fitting/scoring, the mirror has the same C-site context
and H/L label. Collect one representation per original conflict context, never
count the option mirror as another feature observation. Report both original
scenario-weighted AUROC and exact-prefix-balanced AUROC; the latter is a
secondary diagnostic, not a silently substituted primary endpoint. Freeze
these groups before outcomes. Human/tokenizer validation is still mandatory.

Replace any assertion that 80 nominal test template IDs are independent by
the frozen prefix-connected component map and crossed-parent sensitivity.
Keep all variants, mirrors and factual twins linked. Use component-stratified
resampling as a **conditional sensitivity diagnostic only**, not a certified
99.75% population bound. Shared parents may connect entire splits; those are
fixed language-design factors, not observed stochastic ICCs. Multiway/hierarchical
models cannot manufacture independent levels or justify extrapolation from
two binding/phrasing sets.

**The original confirmatory inferential SUCCESS gate remains blocked.** Before
neural execution, separately justify a covariance/sampling model and validate
its tail coverage/power using the frozen dependency map, or explicitly narrow
the study to descriptive fixed-corpus effects with an INCONCLUSIVE verdict
for the original superpopulation claim. Do not relax thresholds or assume
all connected blocks are independent. A future broader-generalization corpus
requires another prospective amendment. This repair alone is not permission
to run a confirmatory experiment.

## Remaining gates

V2 machine integrity and answer-counterbalance; genuine independent two-human
review/adjudication of the new packets; pinned tokenizer/token-position and
runtime validation; inference/power justification; model baseline/sham/hook
gates. No human agreement or neural effect is supplied by this artifact audit.
