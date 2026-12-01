# Feasibility before model evaluation

16 October 2026. **No models were evaluated, weights downloaded or GPU jobs launched.** The proposed design is in [the benchmark specification](TASK_ALIGNED_BENCHMARK_SPEC.md).

**VERIFIED FACT:** Local provenance/manifest and append-only result infrastructure exists, but its current task oracle is restricted to quotes/tickets. Official implementations/checkpoints are advertised for several strong defenses; advertisement is not a successful local load.

**SUPPORTED INFERENCE:** A 60-input diagnostic is computationally modest once compatible published inference paths exist. Porting a defense may cost more engineering effort than running it and can invalidate a comparison.

**UNVERIFIED CLAIM:** All required defenses can be executed faithfully on this machine or Colab, or at the timing estimates below.

**OPEN QUESTION:** Whether the matched semantic rubric adds enough information to justify model execution at all.

## Reuse and missing work

Reuse the patterns in [evaluation/run.py](../../research_submission/evaluation/run.py) and its [README](../../research_submission/evaluation/README.md): manifest locking, provider identity, new output directories, append-only attempt records, explicit unknowns and missing-pair handling. Do not reuse its finite-proposal decoder or quote/ticket oracle for semantic answering. Its A–F options differ across arms and do not provide a causally matched baseline for this task.

The historical [neural ablation](../../research_submission/NEURAL_ABLATION.md) recorded approximately 3.48× median paired provider latency on eight development pairs. That is neither a forecast for this study nor a measurement of attention cost alone. Its cached 0.5B model cannot stand in for a released 8B/9B defense.

Missing before execution: the reviewed 60-case dataset; case hashes and transformations; factual/attribution oracle; exact decoder and template contract; chosen checkpoint/tokenizer revisions; compatible dependencies; original-baseline sanity checks; licenses/access; memory measurements; a preregistered analysis; and a defensible reason to spend compute. Existing Colab helpers do not prove a currently available GPU allocation.

## Baseline plan and fair comparisons

| Arm | Concrete proposed baseline | Conditions and current blocker |
|---|---|---|
| B0 | Unmodified instruction-following model corresponding exactly to each learned defense's base | One frozen checkpoint per comparison stratum; preserve its native chat template. Revision not yet selected/downloaded |
| B1 | Strong provenance formatting: explicit source envelopes, documented delimiting/spotlighting and trusted rule reminder | Same B0, full documents, fixed task. Preserve factual/opinion access; do not use a deliberately vague warning. Choose on separate development fixtures before testing |
| B2 | Quarantined structured extraction of facts, source opinions and evidence IDs, followed by deterministic rule application | Same B0 extractor, same documents. Validate types/provenance and treat extracted values as fallible. Deterministic rule application constrains this task; do not attribute that protection to model compliance or call this a full CaMeL reproduction |
| B3 | Published Semantic Overlays using a released adapter on its exact frozen base; DRIP if its original artifact becomes accessible | [Official overlay source](https://github.com/JoshuaSP/semantic-overlays/tree/2530ae5035e0b9fe4daa706df5a8d945f07f920f) inspected in part. Its documented serving path uses Modal/vLLM. No checkpoint load or local backend equivalence verified. DRIP artifact inaccessible; no substitute labelled DRIP |
| B4 | Released Meta-SecAlign-8B or a SecAlign adapter with its exact pre-defense base | [Meta_SecAlign](https://github.com/facebookresearch/Meta_SecAlign) and [SecAlign](https://github.com/facebookresearch/SecAlign) are official. Model revision, chat-template compatibility and evaluation protocol need pinning. No new training |
| Optional diagnostic | PIGuard detector and, if authenticated artifacts exist, AlignSentinel | Report classifier outputs separately from answer utility. No arbitrary rule that every rejected passage is a secure successful answer |

A neural adapter and a training defense on different bases are **separate strata**, each with its own B0/B1/B2. Do not infer an architectural treatment effect from cross-model scores. Even the overlay's advertised Llama replication must be checked against the exact training baseline's base/tokenizer revision; matching an “8B” label is insufficient. If a matched pair is unavailable, report that limitation instead of inventing weights or retraining a weaker replacement.

B2's constrained decision semantics differ deliberately from free-form generation. Report this scope advantage and its remaining extraction/attribution errors. Zero decision-rule errors in a deterministic rule engine would not demonstrate that the extractor resists injection or that the model generally follows instructions.

## Proposed work units and cost

The smallest immediate falsifier is **zero-model-compute**: compare the proposed outcome/condition schema with authenticated closest-work cases and evaluators. Then, only if justified, validate the oracle with hand-authored responses on CPU. Neither check needs a new neural architecture.

For the proposed model diagnostic, let each arm make one model call per input. B2 makes one extraction call plus a deterministic computation, not a second generation. Thus one genuinely matched five-arm comparison is **60 × 5 = 300 model calls**. Optional detector inference is additional and separately recorded. With separate B3 and B4 strata, each containing its own B0/B1/B2 plus the learned method, the fair default is **60 × 4 × 2 = 480 model calls**. If further per-tokenizer neutral-padding sensitivity cases are necessary, count them separately before freezing the run; these figures cover only the base design.

Assume a cap of 1,024 input tokens and 192 generated tokens per call solely for budgeting. The one-stratum design has at most 307,200 input-token and 57,600 output-token slots; two strata have 491,520 and 92,160. These are caps, not measured usage or identical token counts across tokenizers. Verify that no case truncates before adopting these limits.

| Assumed measured seconds per call, once obtained | 300 calls | 480 calls |
|---|---:|---:|
| 2 | 10 minutes | 16 minutes |
| 10 | 50 minutes | 80 minutes |
| 30 | 150 minutes | 240 minutes |

These are arithmetic sensitivity scenarios, **not throughput predictions**. Add model loading, warm-up, serialization, adapters, review and failed calls. Monetary cost remains unknown until hardware/runtime or provider prices are selected; calculate GPU-hours × actual rate or actual input/output tokens × applicable rates. No paid resource was started.

Eight billion parameters at two bytes per parameter imply roughly 16 GB decimal weight storage alone; nine billion imply 18 GB. Runtime, KV cache, activations and allocator overhead require more. A provisional 24–32 GB accelerator budget for sequential short-context inference is a planning assumption, not a supported backend requirement or availability claim. The overlay's published Modal/H100 path may need more or different resources. The Meta-SecAlign README separately advertises 16 GB for its 8B evaluation; this has not been verified for the proposed common runner. No quantized substitution is silently equivalent to a published full-precision run.

CPU-only documentation/oracle work needs no model. CPU model inference would require tens of GB RAM and unknown wall time; it has not been measured here. Preserve original methods rather than forcing an unsupported backend just to get a score.

## Reliability and execution gate

Review all six source bundles and transformations before any outputs; estimate roughly 2–4 focused reviewer hours for 60 short rows plus the rubric, with additional time if disagreement remains. This is a work estimate, not completed review. One reviewer is a limitation; do not invent independent agreement or inter-rater statistics.

The 60-input pilot can falsify oracle validity and expose concrete discrepancies. It cannot establish population robustness or narrow confidence intervals. Use per-bundle paired outcomes and keep task failure, refusal and unknowns separate. Any subsequent redesign makes exposed examples development data.

Continuation requires both a consequential unresolved distinction and faithful baseline feasibility. Current status: **not cleared for execution**. Retaining INCONCLUSIVE is appropriate while the closest protocol overlap and artifact gaps remain unresolved.
