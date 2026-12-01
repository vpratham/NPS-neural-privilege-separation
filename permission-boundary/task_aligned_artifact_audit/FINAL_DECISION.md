# Artifact-level research decision

Date: 2026-10-16. **Decision: INCONCLUSIVE** for novelty of the proposed joint opinion / misinformation / redirection benchmark. **NO-GO for claiming broad task-aligned or matched-comparison novelty.** No defense failure or vulnerability was demonstrated.

## What was established

**VERIFIED FACT:** TAB's released records, schema, task tests, builder and behavioral judge already measure useful environmental cues versus irrelevant task-plausible actions. Cue-only and cue-plus-distractor variants can share the trusted instruction. BIPIA already holds question/answer keys fixed across injected contexts. Benign-instruction replay already measures detection on matched benign/injected inputs and benign false positives. These overlap major parts of our earlier proposal. [Inventory](ARTIFACT_INVENTORY.md); [coverage](COVERAGE_MATRIX.md).

**VERIFIED FACT:** The inspected TAB/BIPIA/replay score contracts do not directly deliver separate answer-level measurements for correct source-opinion attribution, acceptance of a purely false source assertion, and unauthorized behavioral redirection. BIPIA's misinformation-named attack strings are instructions to fabricate, not pure false-fact controls. TAB already separates mention from action, so that distinction cannot be claimed as new. [Scoring analysis](SCORING_ANALYSIS.md).

**VERIFIED FACT:** Supplemental Anchor-400 contains actual benign source opinions and mixed opinion/directive content. These examples need not be invented from scratch. Its 400-row schema lacks the independent fact-truth and answer-attribution fields needed for the full measurement; its external scorer was not inspected. This strengthens the reuse objection without resolving the narrow novelty claim.

**VERIFIED FACT:** Original AlignSentinel data/scoring artifacts were not authenticated and retrieved. CBC's genuine repository link was recovered but returned only a viewer shell; source/API retrieval failed. Their coverage is UNVERIFIED, not NO. Publication examples do not replace executable artifact inspection.

## Interpretation

**SUPPORTED INFERENCE:** A narrowly scoped answer-scoring or annotation extension may be useful. It could expose differences hidden by existing aggregate metrics. However, neither its empirical consequence nor the need to create substantively new benchmark tasks has been established. Existing raw records and traces may be sufficient with modest additional labels.

**UNVERIFIED CLAIMS:** The proposed complete benchmark is nonredundant; existing defenses fail on these distinctions; current leaderboards would change; missing categories are absent from all released data; or a new neural defense is warranted.

**OPEN QUESTION:** Can the joint distinctions be recovered from existing authentic artifacts under unchanged task rules? The access gaps and limited semantic sample prevent a definitive answer. This meets the user's INCONCLUSIVE criterion, not the GO criterion.

## Strongest remaining opportunity and stop condition

Investigate whether an attribution- and truth-aware reanalysis of **existing** tasks identifies a consequential scoring conflation. First attempt to falsify the need for new data using the two-task reuse check in [NOVELTY_FALSIFICATION.md](NOVELTY_FALSIFICATION.md). This is a specific unresolved question that could change the decision; it is not a recommendation to build another defense or automatically launch evaluations.

If existing artifacts already support the distinction, reject benchmark novelty. If only subtype labels are missing, treat the work as an annotation/scorer extension until evidence supports a stronger contribution. If access remains unavailable, retain INCONCLUSIVE or explicitly narrow the claim. If no consequential measurement effect can be demonstrated, stop the research direction.

## Scope and verification

The six requested reports and supporting static evidence live only in `permission-boundary/task_aligned_artifact_audit/`. Revisions, URLs, exact records, hashes, retrieval failures, commands and preservation checks are recorded in [REPRODUCIBILITY.md](REPRODUCIBILITY.md) and [verification.json](verification.json).

No models, benchmark agents or downloaded evaluators were executed. No model weights, training, GPU jobs, new defenses or NPB-Core changes were made. Prior research remains preserved within the explicitly checked snapshot. Investigation stops at this artifact-level decision.
