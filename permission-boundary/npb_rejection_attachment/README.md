# Rejection-qualifier attachment experiment

**Verdict: FAIL.** The intervention repairs development case D108 but has no effect on the frozen fresh corpus. C1 and C2 each answer 72/91 answerable inputs and abstain correctly on 5/5 ambiguous inputs; both answer 17/32 primary challenges. C3's perfect answers are a provisional diagnostic oracle, not deployable performance.

Start with [FINAL_REPORT.md](FINAL_REPORT.md), [RESULTS.md](RESULTS.md) and [CAUSAL_ABLATIONS.md](CAUSAL_ABLATIONS.md). [PREREGISTRATION.md](PREREGISTRATION.md) defines the unchanged acceptance gate; [FAILURE_ANALYSIS.md](FAILURE_ANALYSIS.md) retains all 19 failures.

All work is isolated here. C0/C1 and the Core permission boundary remain unchanged. The only candidate intervention is attachment.py, applied before the original conflict function using private bindings in conditions.py. Source identity, numeric recognition, period/scope association, host validation and rendering stay frozen.

96 fresh synthetic inputs, four deterministic host conditions, three passes: 1,152 requests, **zero model calls/GPU use**. The original dataset draft and independent agent-review disagreements are retained. No independent human annotation is available.

See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for exact commands, local-history limits and source dependencies. This experiment does not demonstrate neural privilege separation or universal security.
