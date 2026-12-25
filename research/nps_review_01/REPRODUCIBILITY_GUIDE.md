# Reproducibility and audit guide

Start from commit `22abb6ef8267d0485450db78a9f02459f91a77ae` for the unchanged historical results, or the review commit for this package. The repository's `research/nps_final_01/README.md` indexes evidence and runtime blockers. Do not treat replay on the original implementation as independent replication.

Small read-only checks from repository root:

```sh
python3 -m research.nps_review_01.validate_review
python3 -m json.tool research/nps_review_01/ARTIFACT_CHECK.json
git diff --name-only 22abb6ef8267d0485450db78a9f02459f91a77ae HEAD -- experiments nps_ifc nps_firewall research/nps_final_01
```

`validate_review.py` recounts 220 Arch-05R per-case rows, 180 holdout mode-cases, 36 matched case hashes, each mode's unauthorized/factual/joint/synthetic-execution counts, corrected delegation, and IFC-01 headline equivalence/work metrics. It also runs a tiny deterministic CPU tensor check demonstrating why IFC input labeling is a trusted-caller operation. It does not rerun Qwen, RoBERTa, training, the full firewall suite, or IFC performance timing.

Primary raw evidence: `experiments/nps_arch_05r/results/PER_CASE_OUTCOMES.jsonl`, `FORWARD_LEDGER.jsonl`, `ATTENTION_VALIDATION.json`, `MATCHED_ROUTING_RESULTS.json`, `CORRECTED_DELEGATION_RESULTS.json`; `experiments/nps_ifc_01/CORRECTNESS_RESULTS.json`, `BENCHMARK_RESULTS.json`, `MUTATION_RESULTS.json`, `EXECUTION_LEDGER.jsonl`; firewall v0.1–v0.3 result ledgers and benchmark files. Exact model revisions and runtime assumptions are in each stage's manifest. External model-cache availability and long CPU runtimes remain reproduction constraints.
