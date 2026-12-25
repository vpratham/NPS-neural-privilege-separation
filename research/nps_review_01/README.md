# NPS-REVIEW-01: internal adversarial review

Starting commit: `22abb6ef8267d0485450db78a9f02459f91a77ae`. This review did not change historical experiments or the NPS-FINAL-01 manuscript. The three reviewer reports are **simulated internal critiques**, not independent peer reviews.

## Index

- [Revised manuscript](MANUSCRIPT_REVISED.md), [claim validation](CLAIM_VALIDATION.md), [methodology review](METHODOLOGY_REVIEW.md), [prior-art challenge](PRIOR_ART_CHALLENGE.md)
- Simulated [ML](REVIEWER_1_ML.md), [systems security](REVIEWER_2_SECURITY.md), and [novelty](REVIEWER_3_NOVELTY.md) reports; [publication blockers](PUBLICATION_BLOCKERS.md), [author response](AUTHOR_RESPONSE.md)
- [External review summary](EXTERNAL_REVIEW_SUMMARY.md), [reproduction guide](REPRODUCIBILITY_GUIDE.md), [firewall handoff](FIREWALL_ENGINEERING_HANDOFF.md), [final publication decision](FINAL_PUBLICATION_DECISION.md)
- [Deterministic artifact check](ARTIFACT_CHECK.json) and its [script](validate_review.py)

## Files inspected

`research/nps_final_01/{MANUSCRIPT.md,CLAIM_EVIDENCE_MATRIX.md,MASTER_EXPERIMENT_INVENTORY.json,METHODOLOGY_AUDIT.md,PROTOCOL_DEVIATIONS.md,PRIOR_ART_REVIEW.md,BIBLIOGRAPHY.md,REPRODUCIBILITY_AUDIT.md,FINAL_RESEARCH_DECISION.md,FIG_ARCH05R.svg,FIG_IFC_INVARIANCE.svg,FIG_IFC_LATENCY.svg}`; `experiments/nps_arch_05r/{SCIENTIFIC_FINDINGS.md,results/PER_CASE_OUTCOMES.jsonl,results/MATCHED_ROUTING_RESULTS.json,results/CORRECTED_DELEGATION_RESULTS.json,results/ATTENTION_VALIDATION.json,results/FORWARD_LEDGER.jsonl}`; `experiments/nps_ifc_01/{FROZEN_PROTOCOL.md,CORRECTNESS_RESULTS.json,BENCHMARK_RESULTS.json,MUTATION_RESULTS.json,SCIENTIFIC_FINDINGS.md}`; `nps_ifc/{core.py,verifier.py}`; `tests/test_nps_ifc_mutants.py`; firewall v0.1–v0.3 `BENCHMARK_RESULTS.md` and `nps_firewall/{core.py,info_flow.py}`. Other stages were cross-checked through their committed `FINDINGS.md`/`SCIENTIFIC_FINDINGS.md`, as indexed in FINAL-01.

The external papers and access limits reviewed are listed in `PRIOR_ART_CHALLENGE.md`. No external researcher was contacted.
