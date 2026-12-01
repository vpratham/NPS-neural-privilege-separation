# NPB-Neural 2.0 research

**Current gate: NO-GO for architecture implementation/training on the broad proposal; efficacy hypothesis untested.** This isolated directory contains the requested Phase Zero and Phase One investigation. It preserves the existing NPB/Core and CIV evidence.

Read:

1. [Repository audit](research_submission/NPB_NEURAL_2_REPOSITORY_AUDIT.md)
2. [Prior work and novelty comparison](research_submission/NPB_NEURAL_2_PRIOR_WORK.md)
3. [Phase-One decision and reopening conditions](research_submission/NPB_NEURAL_2_FINAL_DECISION.md)
4. [Research log and modification record](RESEARCH_LOG.md)

The twenty-source review does not claim an exhaustive literature search. No NPB2 model, benchmark, training run or security improvement was produced at this gate.

## Reproduce checks

Run from the repository root, using Python's standard library and `shasum`. No model packages, network or GPU are required.

```sh
# Recompute saved-run counts, paired latencies, source integrity and log markers.
PYTHONDONTWRITEBYTECODE=1 python3 permission-boundary/research_submission/decision_20261014/audit_evidence.py > /tmp/npb2-prior-evidence-recheck.json

# Verify this new package.
(cd permission-boundary/npb_neural_2 && shasum -a 256 -c SHA256SUMS)

# Independently verify all six preexisting evidence manifests.
(cd permission-boundary/research_submission && \
  for manifest in SHA256SUMS DECISION_SHA256SUMS CIV_SHA256SUMS CIV_ORDERING_SHA256SUMS CIV_GENERATION_SHA256SUMS CIV_SEMANTIC_SHA256SUMS; do
    shasum -a 256 -c "$manifest" || exit 1
  done)
```

A different audit machine can change the environment fields in the reanalysis JSON. Compare scientific counts/ratios and input hashes, not the entire file hash across machines. These commands check old records; they do not reproduce model inference, application tests or TLC.

The old script deliberately verifies current source against its archived baseline; future source edits can make it fail. Historical `source.zip` and its manifest remain the authoritative implementation for the old results. No historical manifest is extended to include this new directory.
