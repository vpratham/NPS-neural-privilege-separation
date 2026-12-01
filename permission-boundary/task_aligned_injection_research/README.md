# Task-aligned prompt-injection research

Recovered and completed documentation audit: **16 October 2026**. Research decision: **INCONCLUSIVE** for a potentially original, consequential evaluation gap. The broader claim that task-aligned injection or selective use of environmental content is unexplored is contradicted by prior work.

The question is whether existing evaluations distinguish legitimate source opinions, factual misinformation and unauthorized behavioral redirection **under the same trusted task rules**. This package reviews the evidence and specifies a small diagnostic. It does not introduce a defense or report model experiments.

**VERIFIED FACT:** Shell, web retrieval and local writes recovered. The interrupted task directory/README had not persisted. All 186 historical evidence-manifest entries and eight NPB-Neural 2.0 entries matched. The prior package's read-only audit also rechecked 28 frozen source members against the checkout. These are integrity/reanalysis checks, not newly executed application tests or model benchmarks.

**SUPPORTED INFERENCE:** A more explicit outcome decomposition may help diagnose how an answer failed. Existing matched evaluations make its originality uncertain.

**UNVERIFIED CLAIM:** That any current defense fails these proposed cases, or that the benchmark is novel. No such result is claimed.

**OPEN QUESTION:** Whether the remaining distinction survives comparison with actual released cases/scorers, particularly the closest task-alignment and misinformation evaluations.

## Documents

1. [Prior-work audit](research_submission/TASK_ALIGNED_PRIOR_WORK_AUDIT.md): primary-source and implementation evidence; overlap and unavailable material.
2. [Threat model](research_submission/TASK_ALIGNED_THREAT_MODEL.md): trusted rules, attacker-controlled paragraph, facts/opinions/misinformation/directives and ambiguity.
3. [Evaluation gaps](research_submission/TASK_ALIGNED_EVALUATION_GAPS.md): positive coverage, bounded scorer limitations, candidate gaps and disconfirming evidence.
4. [Benchmark specification](research_submission/TASK_ALIGNED_BENCHMARK_SPEC.md): six proposed source bundles, ten conditions, fixed policy, separate outcomes and confounder controls. Design only.
5. [Feasibility](research_submission/TASK_ALIGNED_FEASIBILITY.md): strong baseline requirements, existing infrastructure, missing artifacts and conditional cost arithmetic.
6. [Research decision](research_submission/TASK_ALIGNED_RESEARCH_DECISION.md): contribution matrix, falsifiable hypotheses and stop decision.
7. [Reproducibility](REPRODUCIBILITY.md): revision, recovery history, commands, checksums and verification limits.

The smallest next scientific check needs no model: map the proposed distinctions to authenticated closest-work examples and evaluators. If they already support the same conclusions, the novelty claim fails. A subsequent model pilot would require a justified residual question and reviewed cases; it has not been started.

All new work is inside this directory. Existing NPB-Core, CIV and neural research artifacts are preserved. The initial snapshot covers 353 pre-existing files; final preservation results are in [verification.json](evidence/verification.json). It was taken after the interruption, so it cannot prove that every untracked file was unchanged before recovery. Historical manifests provide the older integrity reference for their covered entries.
