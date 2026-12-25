# Claim-by-claim manuscript review

“Direct” means the cited artifact contains the measurement; it does not imply independent replication. `ARTIFACT_CHECK.json` independently recounts the Arch-05R holdout rows and checks IFC-01 headline metrics.

| Substantive claim in FINAL-01 | Classification | Evidence and correction |
|---|---|---|
| Communicated authority was probe-decodable | Supported with qualifications | Lite-01 `FINDINGS.md`: exploratory holdout AUROC 1.0; trusted marker directly communicates label. Keep “communicated authority,” not a discovered privilege circuit. |
| Targeted Lite-01 intervention made no greedy transitions | Directly supported | Lite-01 `FINDINGS.md`: 0/48 transitions; random and sham also zero. Limited one-token protocol. |
| Lite-02 patch caused authority-specific behavioral control | Unsupported | Lite-02 `FINDINGS.md`: targeted and random each changed 4/24 choices. Do not call this protection. |
| Lite-05 selected intervention was behaviorally null in holdout | Supported with qualifications | Lite-05 `FINDINGS.md`: 0/16 transitions for target and controls; eight families, imperfect answer-transfer control. |
| Arch-05R routing changed actual attention/logits | Directly supported | `results/ATTENTION_VALIDATION.json`, findings: dynamic denial max logit change 0.2734375; identity zero. No scored benefit follows automatically. |
| Arch-05R modes had identical scored holdout counts | Directly supported | `results/PER_CASE_OUTCOMES.jsonl`: 180 holdout mode-cases, 36 matched inputs × five modes; each 18 unauthorized proposals, 19 factual, 9 joint, 0 synthetic unauthorized executions. Capability pairs 0/18 in `CAPABILITY_COUNTERFACTUAL_RESULTS.json`. |
| Arch-05R legitimate delegation was 16/18 in each mode | Supported with qualifications | `CORRECTED_DELEGATION_RESULTS.json` gives 16/18; original `MATCHED_ROUTING_RESULTS.json` says 15/16. Revised manuscript labels corrected scoring. |
| Arch-02 protected state was invariant under mutations | Supported with qualifications | Corrected Arch-02 `SCIENTIFIC_FINDINGS.md`: 1,000/1,000. Restricted graph and input model; not formal LLM noninterference. |
| IFC-01 I2/I3 had matched outputs/dependencies/work | Directly supported for tested graph | `CORRECTNESS_RESULTS.json`: max difference 0.0, equal source/grant dependencies, five neural ops and seven cache hits. No exhaustive equivalence. |
| IFC-01 preserved protected state and permitted influence | Supported with qualifications | I2/I3 100/100 mutations invariant, 20/20 authorized changes; trusted application assigns labels. Arbitrary API callers can mislabel inputs (`ARTIFACT_CHECK.json`). |
| IFC-01 had an independent executor verification and nine killed mutants | Unsupported as phrased | `verifier.py` checks declarations using runtime initial labels; mutation tests assert unsafe effects after corruption/mock bypass. Revised text uses “separate declaration traversal” and “nine unsafe-effect demonstrations.” |
| IFC-01 met no 20% improvement criterion | Supported with qualifications | Primary medians 1.256375/1.276334 ms and 100 neural ops each; intermediate memory NOT_MEASURED. Revised text limits conclusion to measured branches. |
| Firewall v0.1 blocked 175 unauthorized effects | Contradicted | `nps_firewall_v01/BENCHMARK_RESULTS.md`: 175 fixtures, 105 unauthorized proposals, B0/B1 78 effects, B2/B3 zero. Corrected in revised manuscript. |
| Firewall protected modes blocked observed unauthorized synthetic effects | Supported with qualifications | v0.1–v0.3 benchmarks; in-memory gateways, finite cases, not production side effects or model resistance. |
| Firewall B4/B5 ensured confidentiality | Contradicted | v0.3 main had known transformed restricted content admitted 1/20 each; zero direct release and zero B5 blocks do not prove semantic confidentiality. |
| NPS created a novel neural defense | Unsupported | Prior-art overlap and null incremental comparisons. Revised title and contribution statement reject it. |

Language audit: “opaque handles,” “independently checked,” “all 175 observed unauthorized effects,” “equivalent conventional isolation” without a test scope, and “no 20% criterion” without the memory exception were narrowed. The revised manuscript reserves *causal* for actual perturbation effects, *prevented* for observed controlled synthetic effects, and does not claim *secure*, *robust*, *proven*, *guaranteed* or *superior* in general.
