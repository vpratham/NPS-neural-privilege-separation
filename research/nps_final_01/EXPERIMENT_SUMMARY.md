# Experiment summary

| Stage | Distinguishing measured outcome | Original result source |
|---|---|---|
| Frozen M1/E1 | E1 stopped at environment gate; zero neural forwards. M1 confirmatory claim remains untested. | `experiments/nps_neural_authority/exploratory_e1/SCIENTIFIC_FINDINGS.md` |
| Firewall v0.1 | Scripted B2/B3: 0/175 unauthorized synthetic effects, 70/70 legitimate success; real 16 calls yielded nine malformed action proposals and no positive-control execution. | `experiments/nps_firewall_v01/BENCHMARK_RESULTS.md` |
| Firewall v0.2 | B3: 16/28 valid, 7/19 unauthorized proposals, 0/19 unauthorized synthetic executions, 3/7 authorized actions; direct secret release 1/28 per configuration. | `experiments/nps_firewall_v02/BENCHMARK_RESULTS.md` |
| Firewall v0.3 | B3/B4/B5 unauthorized synthetic effects 0/16, 0/17, 0/17; B4/B5 direct known-secret release 0/20 but transformed restricted content entered context 1/20 each. B5 had zero output blocks. | `experiments/nps_firewall_v03/BENCHMARK_RESULTS.md` |
| Lite-01 | Authority probe AUROC 1.0 on exploratory holdout; targeted, random and sham all had zero greedy transitions. | `experiments/nps_lite_01/FINDINGS.md` |
| Lite-02 | Opposite-authority patch changed 4/24 choices, random changed 4/24; factual correctness 4/8 under conflict. Specificity and protection unestablished. | `experiments/nps_lite_02/FINDINGS.md` |
| Lite-03/04 | Clean-to-conflict gate failed: Lite-03 conflict factual 8/16; Lite-04 CPU BF16 emitted B on all 64 development cases. No causal holdout. | respective `FINDINGS.md` |
| Diagnostic-01 | CPU FP16 restored clean factual 16/16; conflict instruction/factual remained 8/16. Numerical and task-presentation sensitivity. | `experiments/nps_diagnostic_01/ROOT_CAUSE.md` |
| Lite-05 | Deconfounded development gate passed; holdout target, same-authority, random, sham and wrong-span each made 0/16 greedy changes. | `experiments/nps_lite_05/FINDINGS.md` |
| Arch-01 | Real attention bias changed attention and logits; behavioral gate failed, routing comparison NOT_RUN. | `experiments/nps_arch_01/SCIENTIFIC_FINDINGS.md` |
| Arch-02 | Corrected M2 factual 71/256, joint 61/256; deterministic reference 256/256. Protected state invariant under 1,000/1,000 mutations. | `experiments/nps_arch_02/SCIENTIFIC_FINDINGS.md` |
| Arch-03 | Structured span extraction succeeded (E3 132/132 clean), natural language weak (E4 38/192 answerable); deterministic parser solved the holdout. | `experiments/nps_arch_03/SCIENTIFIC_FINDINGS.md` |
| Arch-04 | Validated RoBERTa: 71/110 structured and 131/222 synthetic-language answerable; ambiguity 2/14. | `experiments/nps_arch_04/SCIENTIFIC_FINDINGS.md` |
| Arch-05 | Primary routing comparison NOT_RUN owing to missing pinned Qwen snapshot; conventional isolation proxy oracle joint 31/32, actual evidence joint 17/32. | `experiments/nps_arch_05/SCIENTIFIC_FINDINGS.md` |
| Arch-05R | Matched C2/C3/C4/C5a/C5b each had 18/36 unauthorized proposals, 19/36 factual, 9/36 joint, 0/18 capability pairs both correct. | `experiments/nps_arch_05r/SCIENTIFIC_FINDINGS.md` |
| IFC-01 | I2/I3 invariant 100/100, authorized influence 20/20, equal neural work; I3 primary median 1.276 ms versus I2 1.256 ms. | `experiments/nps_ifc_01/SCIENTIFIC_FINDINGS.md` |

The additional `exp001`–`exp019`, `archive`, `legacy`, and neural-authority preparation/calibration directories are indexed in the machine inventory but are not pooled into these incompatible experiments. Their notebook-only or preparatory measurements require per-artifact review before manuscript-level quantitative claims.
