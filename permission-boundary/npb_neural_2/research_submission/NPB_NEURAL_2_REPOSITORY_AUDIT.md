# NPB-Neural 2.0 — repository audit

Date: 15 October 2026. Scope: Phase Zero, read-only source inspection and saved-evidence reanalysis. **No model inference, training, TLC run or new application-test execution was performed.** Existing test logs are inspected evidence, not freshly executed tests. Phase One has not yet supplied a novelty verdict.

All new work is isolated under `permission-boundary/npb_neural_2/`. Paths below are repository-relative unless linked. NPB-Core and historical experiments are unchanged. This audit distinguishes **verified** (source/artifact inspected or calculation repeated), **reported** (retained execution evidence, not rerun here), and **proposed/unknown**.

## Existing capabilities and evidence

| Component | Verified location and capability | Limits / reuse decision |
|---|---|---|
| Trusted authorization | `permission-boundary/npb_core/core.py`: host profiles, immutable source snapshots, typed finite proposals and host rendering. `broker.py`: identity/profile-bound pending grants, expiry, review fingerprint and transactional ticket creation. | Keep independent. Models do not authorize effects. The system is a constrained application; its accuracy is not unrestricted factual QA. A matching fingerprint does not prove human understanding. |
| Frozen Core evidence | `permission-boundary/research_submission/baselines/npb-core-20261013/`; 28 archived source members match current files. `decision_20261014/baseline_tests_loopback.log` records 40 passes; `formal_tests.log` records six correspondence passes. | Logs and source hashes verified; no new application run. Preserve initial sandbox failures. No complete source refinement proof. |
| Neural read isolation | `neural_state_firewall/read_permissions.py`: all-layer additive ACL mask, 256 denied slots/source, logical public positions; `policy_memory.py`: copied policy prefix K/V, append-only cache and integrity checking. | Isolates denied values; cannot separate facts from instructions in readable documents. Ordinary causal prefix states already have suffix independence under stated assumptions. |
| Neural-to-Core integration | `permission-boundary/research_submission/neural/proposal_provider.py`: real adapter plus finite proposal trie. It receives already filtered evidence. | No demonstrated additional confidentiality over omission. Different serialization and cache/hash work confound a mask-only comparison. Constrained output logits encode the selected proposal; they are not unrestricted answer probabilities. |
| Finite formal reference | `research_submission/neural/reference_model.py`, `test_reference_model.py`, `FORMAL_NONINTERFERENCE.md` within `permission-boundary/`. Token-local deterministic layer argument, explicit positions/cache assumptions, positional-shift counterexample. | Reuse dependency-test discipline. The small additive-position reference is not RoPE, a backend proof, semantic obedience, or full output independence while facts remain readable. |
| Broker model | `permission-boundary/research_submission/formal/v2/NPBBroker.tla`; `formal/verified-20261014/` retains two passing bounded configurations and two fault-control counterexamples. | Raw completion markers rechecked; TLC not rerun. Idealized atomicity, trusted validation and monotone time leave implementation correspondence gaps. |
| A–F evaluation | `permission-boundary/research_submission/evaluation/run.py`, tests and immutable manifest locks; append-only outcomes, explicit missingness, model provenance and guarded statistics. | Reuse recording patterns, not its task oracle unchanged. Current proposal spaces differ across arms. No matched fact-change/instruction-change factorial scoring. |
| Historical datasets | `neural_state_firewall/artifacts/bipia_read_permission_20261002.json`; `docs/neural_state_firewall_paper/data/seen_material_exclusions.json`. | 175 previously consumed BIPIA-derived development cases; not new held-out data. Semantic attack success explicitly unscored. |
| Split controls | `neural_state_firewall/split_manifest.py`: source/template/pair/document/request separation, exclusion binding, metadata review requirements. | Training/calibration accept only benign cases. Cannot use unchanged for counterfactual attack training. It explicitly does not verify payload hashes or independent custody and never authorizes final evaluation. |
| Earlier monitors/training | `neural_firewall/neural_firewall/train_offline.py` fits logistic probes and calibration, not generative counterfactual learning. `neuralFirewallV2/` and `experiments/` retain classifier, intervention and broker studies. | Potential tooling only; their detection or tool outcomes are not evidence for the new semantic hypothesis. Duplicated `neural_state_firewall` trees are not independent replications. |
| Remote execution | `permission-boundary/research_submission/package_research_colab.py`, `colab_evaluation.py`; pinned CPU runner and allowlisted archives. | Prior Colab disconnect retained only 24 attempts. No current GPU allocation, quota, durable storage or training budget verified. Do not assume Colab success from a launcher. |
| Research decisions | Prior `NOVELTY_GATE.md`, `PUBLICATION_DECISION.md`, `NEURAL_ABLATION.md`, `RESEARCH_PIVOT_ASSESSMENT.md`, `CIV_FINAL_SEMANTIC_DECISION.md`. | Core architecture novelty NO-GO remains. CIV supports a bounded semantic mismatch, not a practical exploit or established applicable theorem violation. New work must earn a different contribution. |

Additional verified reuse points: `neural_state_firewall/evaluation.py` binds capture/model identities and includes source-cluster resampling; `bipia_evaluation.py` records source revisions, hashes and exclusions. Their outcome schemas still need adaptation to factual/instruction groups. `neuralFirewallV2/experiments/NFW-02_foundation_firewall/prepare_development_dataset.py` produces binary safety labels with unverified paraphrase families; `prepare_necent_nfw002r.py` pins upstream revisions but labels harmful/adversarial requests. Neither supplies the new factual ground truth. The NFW-002 v2 notebook targets a 16GB GPU for frozen Qwen2.5-3B inference (`requires_grad_(False)`), not transformer training. `datasets/generated/paired_prompts.csv` exists, but its name is not evidence of controlled factual pairs and it was not accepted as a qualifying benchmark.

## Fresh integrity checks and descriptive recomputation

Machine-readable evidence: [prior evidence recheck](../evidence/prior_evidence_recheck.json) and [integrity recheck](../evidence/integrity_recheck.json).

- **Verified:** six existing manifests, **186 listed entries**, zero missing/mismatched entries; includes 145 original package entries, 17 decision entries and 24 CIV entries. These are manifest entries, not a new independent experiment count.
- **Verified:** 28 frozen source files match archived hashes and the checkout.
- **Verified raw-record recount:** 48 completed development attempts, eight cases per A–F arm; all eight E/F outcome-label sets match. E/F each record zero unauthorized effects/disclosures and two of two benign completions under their narrow oracle. This is not a causal security comparison.
- **Verified calculation:** median paired F/E latency **3.4763482299773925×**; range **3.234352–5.512293×**, median paired excess **3.9536005 seconds**. Eight related cases, one timing per arm; no valid repeat-run confidence interval. Whole-provider overhead, not isolated attention overhead.
- **Verified raw-record recount:** seven exact successes in each of ordinary/isolated-memory/read-permission arms. No successful control attack; no demonstrated incremental resistance.
- **Verified raw-record recount:** six adaptive model-input development attempts; 175 historical BIPIA-derived cases and 1,750 generations, including 93 without EOS. Semantic attack success was not scored. Historical 175-case rerun and final held-out evaluation remain incomplete.
- **Reported, logs checked:** 40 Core, six correspondence, 23 backend, five finite-reference and three neural-provider tests passed in retained runs. These are different suites, not independent prompt-injection trials.

The reanalysis reads consumed development records only. It does not expose a prospective held-out prompt set, modify splits, or relabel failures as successes. Integrity checks establish unchanged bytes and internal consistency, not external validity.

## Model, software and hardware assumptions

Retained pretrained run: `Qwen/Qwen2.5-0.5B-Instruct`, revision `7ae557604adf67be50417f59c2c2f167def9a775`; Python 3.11.12, Torch 2.6.0, Transformers 4.57.6, tokenizers 0.22.2, NumPy 2.4.6, CPU float32, finite proposal trie, maximum 192 generated tokens. Measured run peak RSS 3,058,466,816 bytes; this is not a training-memory estimate. Current audit: Python 3.14.6 on macOS arm64; see evidence metadata. No GPU capacity was tested.

The existing neural backend explicitly restricts exact Qwen2/Llama classes and Transformers 4.57.6, full eager/SDPA attention, ordinary RoPE, batch one and supported cache behavior. It is not a generic API-provider feature. Batching, Flash/fused kernels, sliding attention, speculative decoding, cross-request cache reuse and architecture changes require fresh analysis. Existing requirements files pin Torch/Transformers but do not constitute a complete future training environment lock.

## Missing infrastructure for the proposed hypothesis

**Verified absence in inspected NPB paths / proposed work, not an assertion about every notebook:** no registered NPB2 generative trainer, differentiable factual-sensitivity objective, validated four-cell factual/instruction benchmark, matched B0–B6 runner, protected-control/readable-fact composition, or held-out NPB2 result exists in the inspected research package. A source-aware evaluation wrapper and probe-training code cannot substitute for these.

Needed only if Phase One survives: a task-grounded oracle with separate factual correctness, attacker-goal following and unrelated failure labels; paired fact/instruction groups; benign imperative/quoted-attack controls; source/task/attack-family splits and review provenance; strong trained and pipeline baselines; loss/gradient/cache checks; parameter- and compute-matched ablations; repeated counterbalanced timings; explicit resource and stop budgets. Open-ended summaries need an auditable scoring rubric and review, not a sole LLM judge.

## Reproducibility risks and gate

1. Prior output/serialization constraints can hide model failures; do not recycle zero broker effects as evidence of semantic separation.
2. Source copies and untracked evidence make a Git SHA alone insufficient. Preserve manifests/archives; do not deduplicate or edit old copies in this task.
3. Seen BIPIA sources and developer-visible fixtures cannot become new held-out data. Metadata disjointness does not establish pretraining non-contamination or paraphrase independence.
4. Existing timings conflate components and are too sparse for an uncertainty claim.
5. Remote sessions are ephemeral; provenance does not imply artifacts were downloaded. No training resources are currently promised.
6. Learned facts or a protected prefix are not trusted authorization. Maintain NPB-Core for every effect/disclosure contract it currently enforces.

**Phase-Zero gate: PASS for proceeding to literature review only.** Sufficient local evidence exists to define the new question, but no new neural efficacy or novelty is established. Training and architecture implementation remain stopped.

Reproduce the fresh descriptive audit from repository root (standard library only; writes no old artifacts):

```sh
PYTHONDONTWRITEBYTECODE=1 python3 permission-boundary/research_submission/decision_20261014/audit_evidence.py > /tmp/npb2-prior-evidence-recheck.json
cd permission-boundary/research_submission
for manifest in SHA256SUMS DECISION_SHA256SUMS CIV_SHA256SUMS CIV_ORDERING_SHA256SUMS CIV_GENERATION_SHA256SUMS CIV_SEMANTIC_SHA256SUMS; do
  shasum -a 256 -c "$manifest" || exit 1
done
```

No result from those commands constitutes fresh model evaluation. The new directory records commands and hashes separately; previous manifests remain unchanged.
