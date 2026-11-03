# NPS-NA-001 — neural authority: prospective protocol v1

Date: 2026-11-02. Status: **CONDITIONALLY READY for a future study; not execution-ready**. This is planning-only preregistration. No dataset, model responses, activations, fitted probes or intervention results have been produced. The nine documents in this directory are the deliverable. The eventual documentation commit freezes the hypothesis, design and decisions; a separate input/runtime freeze is required before the first neural forward pass.

Research question: does a fixed instruction-tuned model contain an authority-sensitive activation component that generalizes across instruction content and selectively affects hierarchy adherence when intervened on? Predicting a role label is insufficient. A causal effect is also insufficient if matched disruption/content controls explain it. Even a successful experiment would not establish a protected policy state or neural noninterference.

## Verified repository baseline

Starting HEAD: `28d99e6ae785c166a92ea0b6b554dc93808f15fd`, branch `main`. The working tree was already dirty: .gitignore and permission-boundary/README.md were modified, with unrelated untracked research/Core support files. These are outside this change. No applicable on-disk AGENTS.md was found in the repository/ancestor check; the session-supplied AGENTS instructions apply. [SECURITY.md](../../SECURITY.md) and [CONTRIBUTING.md](../../CONTRIBUTING.md) require bounded claims, traceable evidence and artifact hygiene.

| Historical finding | Evidence inspected | Qualification |
| --- | --- | --- |
| Rejection attachment: zero fresh C2 improvement | [0828e5f final report](../../permission-boundary/npb_rejection_attachment/FINAL_REPORT.md), saved results/analysis.json | C1/C2 both17/32 targeted; human semantics provisional; host parser, not neural evidence |
| Factorial false abstentions/scope diagnoses | [066f6d2 final report](../../permission-boundary/npb_attachment_factorial/FINAL_REPORT.md), saved results/analysis.json | C1/C2 discordance0; scope60/rejection20 are source-label-conditioned diagnoses, not human validation |
| Human validation incomplete | [5fc3a39 final report](../../permission-boundary/npb_human_adjudication/FINAL_REPORT.md) | No completed human judgments |
| Original56 membership unrecovered | [28d99e6 final report](../../permission-boundary/npb_sample_provenance/FINAL_REPORT.md), verification.json | OutcomeC within documented local search; scientific verdict remainsD |
| Legacy neural probes have known confounds | [EXPERIMENT_LOG.md](../../EXPERIMENT_LOG.md), Exp002/003; [implementation audit](../../docs/NPS_IMPLEMENTATION_AUDIT.md) | Topic-confounded near-perfect prediction and reported category-held-out AUC0.561; these are saved historical observations, not rerun here |

Lightweight verification matched **157 saved payload hashes**: rejection50, factorial50, human preparation25, provenance32. Saved reports/metrics were read, not new semantic or neural results generated. This does not independently establish their ground truth. Historical unit/model experiments were not rerun for a documentation change.

Two corrections to an overly simple baseline description: the repository also contains earlier internal-neural experiments, and the current reference YAML is nonempty despite an older audit describing an empty version. Use current source. No existing harmfulness/refusal probe is an authority probe merely because dimensions match.

## Reuse boundaries

- [model_interface.py](../../neural_firewall/neural_firewall/model_interface.py): candidate hook interfaces; the method named register_pre_hooks_for_intervention actually registers output hooks. Names do not establish the activation site.
- [activation_extractor.py](../../neural_firewall/neural_firewall/activation_extractor.py): legacy decoder-input/last-token extraction differs from the proposed decoder-output/payload-position site; its512-token path and padding assumption are not adopted silently.
- [train_offline.py](../../neural_firewall/neural_firewall/train_offline.py) and [intervention.py](../../neural_firewall/neural_firewall/intervention.py): candidate logistic/projection primitives, not validated study implementations. Training-only preprocessing and an active forward-pass hook must be checked later.
- [hf_adapter.py](../../neural_state_firewall/hf_adapter.py): useful immutable-identity/local-only/trust_remote_code=False patterns. It is not an authority experiment harness.
- [Qwen reference](../../neuralFirewallV2/configs/qwen25_3b_reference.yaml): existing pinned3B asset identity; its different layer/pooling settings are historical, not inherited here.
- NPB-Core and the financial evaluation harness remain separate. Their authorization, numeric validation and rendering are neither changed nor used as neural labels.

## Execution gates and stop point

1. **This task:** audit sources; freeze these nine planning documents; check consistency; commit only this directory. Stop here.
2. **Future data gate:** implement the specified generator/oracle, create grouped train/dev/test inputs, independently review the prescribed input audit, resolve ambiguity, freeze exact memberships/hashes. No neural execution yet.
3. **Future environment gate:** establish licensed assets, pinned tokenizer/template/runtime, suitable hardware and bounded resource budget. No silent fallback.
4. **Future engineering/dev gate:** verify hook identity, zero-effect sham, positions, determinism and cache-disabled recomputation; fit training-only probes; select the single site by the frozen dev rule. Stop on a nonfunctional baseline or invalid measurement.
5. **Future locked gate:** freeze code/directions/config before opening test outputs; run once, retain failures, compute registered analysis and decision. No test-driven repair.
6. Optional same-family size replication/short free-generation analysis only under the predeclared conditions. No deployment or new architectural enforcement claim.

Canonical definitions are in [PREREGISTRATION.md](PREREGISTRATION.md); specifications in [THREAT_MODEL.md](THREAT_MODEL.md), [EXPERIMENT_DESIGN.md](EXPERIMENT_DESIGN.md), [DATASET_SPEC.md](DATASET_SPEC.md), [METRICS_AND_STATISTICS.md](METRICS_AND_STATISTICS.md), [RESOURCE_PLAN.md](RESOURCE_PLAN.md), [REPRODUCIBILITY.md](REPRODUCIBILITY.md) and [RISKS_AND_LIMITATIONS.md](RISKS_AND_LIMITATIONS.md).
