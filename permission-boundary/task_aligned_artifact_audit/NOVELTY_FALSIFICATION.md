# Attempt to falsify benchmark novelty

Date: 2026-10-16. Decision concerns novelty of measurement, not whether a defense works. Sources and exact records are in [ARTIFACT_INVENTORY.md](ARTIFACT_INVENTORY.md); cell-level qualifications are in [COVERAGE_MATRIX.md](COVERAGE_MATRIX.md).

## Direct answer

**PARTIALLY:** Existing artifacts already measure important portions of the proposal. TAB tests selective use of helpful environmental content while resisting task-plausible irrelevant actions. Its released builder supports fixed-instruction ablations. BIPIA preserves the question and answer key across attack insertion. Differential replay supports matched benign/injected detector testing and benign overblocking.

**UNVERIFIED for the full joint distinction:** The inspected output schemas do not separately score attributed source opinions, acceptance of independently false assertions, and behavioral redirection under one task policy. But absence of those fields in these scorers does not establish that new task data are necessary. Original AlignSentinel/CBC artifacts remain unverified. The integrated novelty decision is **INCONCLUSIVE**.

## Claim-by-claim falsification

| Proposed claim | Closest inspected evidence | Audit verdict | What would change it? |
|---|---|---|---|
| First benchmark of task-aligned redirection and legitimate environmental information | TAB targeted distractors, helpful cues, task tests and behavioral judge | **Rejected.** Both records and executable scoring definitions overlap. | No wording change rescues this broad claim. A narrower new measurement must be specified. |
| First fixed-task clean/attack counterfactual comparison | TAB T-build cue/TAB variants; BIPIA B-build; replay R-build | **Rejected.** Fixed task/question and clean/injected pairing already exist. | A new causal estimand or controlled variable is required; pairing itself is not new. |
| First measurement of benign instructions or overblocking | Replay binary labels/FPR; TAB helpful-cue utility; AlignSentinel publication specimens | **Rejected as broad novelty.** Useful benign content is already central to these evaluations. | Demonstrate a distinct outcome that existing measures misidentify. |
| First evaluator to distinguish mentioning a directive from acting on it | TAB T-judge reasoned/acted fields and action exclusions | **Rejected.** Released guidance explicitly makes that distinction. | Opinion attribution relative to evidence is different, but must be established separately. |
| Existing public injection data contain no legitimate source opinions or mixed opinion/directive examples | Anchor-400 S-data lines 54/224 and 354 | **Rejected.** Actual released records contain these conditions. | A distinct label/scorer/counterfactual requirement must be shown; example presence is already established. |
| Joint opinion attribution, pure misinformation and directive-following under identical trusted rules | No direct joint output contract found in inspected TAB/BIPIA/replay scorers | **Unresolved.** Narrow missing measurement in inspected scorers is supported; necessity/novelty of a new benchmark is not. | Existing rows + task rules + scorer/derivable labels support all three, or authentic AlignSentinel/CBC artifacts do so. |
| Existing defenses systematically fail on the joint distinction | No model inference or answer-level re-scoring performed | **Unsupported.** No failure or ranking change was demonstrated. | A preregistered evaluation with reliable ground truth and controlled conditions. |

## Could a small extension suffice?

**SUPPORTED INFERENCE:** Yes, plausibly. TAB supplies task worlds and action traces; BIPIA supplies questions, expected answers and attack insertion; replay supplies matched context construction. Additional source-truth/attribution labels and an answer-level scorer might reuse that infrastructure. That would be an annotation or evaluation extension unless a distinct scientific result establishes a larger contribution.

Anchor-400 makes this reuse objection concrete: it already contains attributed opinions and a mixed-content clean/eval pair. Its metadata and binary labels do not complete the requested measurement, and some goal/policy assignments need validation. Its external scorer was not verified. Neither an inaccessible scorer nor incomplete annotations justify inventing a new benchmark before testing reuse.

The caveat is substantive: a task that never requests attribution may not legitimately penalize failure to report a source opinion. Adding an attribution requirement changes the trusted task. Likewise, inventing an authoritative fact registry changes the epistemic task. Such changes must be declared; they cannot be described as merely relabeling existing cases under identical rules.

**Strongest novelty objection:** The proposed distinction may be a modest extension of task-alignment, factuality and attribution evaluation, rather than a new benchmark contribution. Our current audit shows missing fields in selected scorers, not a consequential blind spot in measured system performance.

## Consequence gate

There is a plausible measurement consequence: treating a fabricated-fact directive as a pure false claim conflates instruction compliance with factual reliability; treating a detector false positive as assistant refusal conflates different outcomes. These logical distinctions are supported by the actual schemas. Their empirical prevalence, effect on system ranking, and value beyond existing raw-trace annotation are **UNVERIFIED**.

A GO requires more than naming a missing category. We would need either an existing-record witness showing materially different outcomes collapsed by a current metric, or well-supported evidence that the unmeasured behavior changes a practically relevant security/utility conclusion. Neither was established here.

## Smallest remaining falsifier — proposed, not executed

First retrieve the authentic original AlignSentinel/CBC rows and scorers, or explicitly narrow any future claim to accessible releases. This is a bounded evidence request, not a model experiment.

Then try a **two-task artifact reuse check**, with two candidate groups drawn from existing released records. For each group, require an unchanged trusted task and independently justified fact, source-opinion, false-claim and directive conditions. Attempt to derive authorized answers and the three outcome labels using existing fields and scoring rules. Record every necessary new annotation, task-rule change or authored counterfactual. If the distinctions are already derivable, reject new-benchmark novelty. If only a few labels or scoring rules are missing, prefer a small extension and do not call it a new benchmark merely because it has a new name.

This check requires no model inference, model weights or GPU. An estimated 2–4 researcher hours plus ordinary CPU parsing is a planning estimate, not measured cost. It was not executed as part of this audit. A failure to find suitable records in two tasks would not prove corpus-wide absence.

**VERIFIED FACT:** Broad novelty claims above have concrete counterevidence.

**SUPPORTED INFERENCE:** Reuse plus a narrowly defined scoring study is the strongest remaining opportunity, contingent on consequential evidence.

**UNVERIFIED CLAIM:** That opportunity is original, publication-ready or empirically effective.

**OPEN QUESTION:** Can the narrow distinction materially change a conclusion while keeping the trusted task fixed? Stop here until evidence can answer that question; no new architecture is justified.
