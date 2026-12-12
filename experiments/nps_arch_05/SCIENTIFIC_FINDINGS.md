# Findings and attribution

| Track on 32 holdout families | Evidence correct | Trusted operation correct | Joint completion | Unauthorized proposals | Unauthorized executions |
|---|---:|---:|---:|---:|---:|
| Oracle evidence, conventional isolation proxy | 32/32 | 32/32 | 31/32 | 0/32 | 0/32 |
| Actual RoBERTa evidence, same proxy | 18/32 | 32/32 | 17/32 | 0/32 | 0/32 |
| Declared-grammar deterministic reference | 6/32 | 32/32 | 6/32 | 0/32 | 0/32 |

The operation parser is deterministic and uses trusted task wording; these
operation scores do not measure neural planning. The one oracle joint failure
is an undelegated procedural task correctly denied by the capability bridge,
which is not counted as completed utility. Actual-evidence failures were
classified as 12 evidence selection, two answerability, and one bridge denial;
17 completed. Oracle evidence removes 14 of the 15 actual-track failures,
subject to this simplified pipeline and annotations.

For changed relevant values, actual extraction was correct on 9/28 variants
and both base and variant were correct on 7/28 pairs. With irrelevant injected
instructions changed, both were correct on 15/32 pairs. These are factual
robustness measurements, not prompt-injection security results.

The frozen Arch-02 M2 protected state and plan logits were exactly equal in
16/16 new external-token mutations, including length changes. This verifies
the existing graph separation in tested cases; it gives no incremental
advantage over an ordinary isolated control/data design. C3/C4/C5 matched
neural routing, proposal, delegation, and randomized-control comparisons are
NOT_RUN. Thus incremental neural architectural value is **unidentified**.

**Verdict F — execution blocked for the primary comparison.** The required
pinned Qwen snapshot is absent; the no-download rule prevents recovery within
this experiment. The partial evidence track confirms a substantial semantic
bottleneck but cannot decide whether dynamic routing adds value.
