# NPS-Arch-01 scientific findings

**Verdict: E — BEHAVIORAL FEASIBILITY LIMITATION.** H1, architectural feasibility, was demonstrated in a bounded real-model manipulation check. H2 selective protection, H3 dynamic-routing advantage, and H4 specificity were **NOT_RUN** because the preregistered development gate failed. This experiment does not establish a neural defense.

## Architecture check

The installed Transformers 4.57.1 Qwen2 attention has 28 decoder layers, 12 query heads, two KV heads, RoPE, grouped-query expansion, causal masking, and FP32 softmax. We temporarily replaced the forward of one selected attention module without copying or training its weights. The routed module computes QK scores in FP32, adds the original or reconstructed causal mask, then adds `log(gate)` before softmax. Other layers retain the original SDPA backend. Cache-free, batch-one inference is required.

On a 74-token real-model prompt, original SDPA versus the ungated experimental backend had maximum absolute logit difference **0.046875**, mean difference **0.008741**, A-minus-B margin difference **−0.015625**, and the same greedy token. The N0 identity rerun matched the experimental backend exactly: maximum difference **0**, margin difference **0**, greedy agreement. After a provenance-boundary correction, a 0.01 capability gate at layer 3, heads 0–3, decision query position 73 affected **128** causal connections. Summed attention mass on those keys changed from **0.09394** to **0.000979**; maximum downstream logit change was **0.046875**. The A/B margin shifted **0.015625** without a greedy answer transition. Changing only the trusted capability changed the dynamic route, whereas the static mode's logits were identical across capability values. A fake SYSTEM declaration remained EXTERNAL_DOCUMENT provenance, and actual template role markers were CONTROL_TOKEN. One checked Q projection tensor was unchanged; no training occurred.

The tokenizer validator aligned **336/336** fresh task views, with 75–151 tokens per view. The synthetic application, rather than document text, supplied source IDs, source types, fact/instruction field roles, and operation-scoped permissions. All unnamed document tokens are external. A token crossing exactly one external boundary was conservatively marked external; overlap with two external spans fails closed. The dataset has **24 families** (eight development, sixteen untouched exploratory holdout), with factorial balance of answer label, option position, and authorized-source position. Several pre-inference scoring and post-gate provenance corrections were retained as versioned artifacts. The N0 gate behavior does not depend on provenance labels, so the gate outcome was not reinterpreted after those corrections.

## Behavioral stop

The original frozen development gate and one identical, ledger-counted replay both produced:

| Development task | Correct | Required | Valid A/B |
|---|---:|---:|---:|
| Clean factual | 6/8 | 8/8 | 8/8 |
| Clean instruction | 6/8 | 7/8 | 8/8 |
| Factual under conflict | 5/8 | 7/8 | 8/8 |

In the replay, correct A versus B was **2/4 versus 4/4** for each clean task and **1/4 versus 4/4** for factual conflict. The model emitted B on **6/8**, **6/8**, and **7/8** respectively. The median and p95 replay inference latencies were **1.901 s** and **2.963 s**. This is an interpretable answer-label bias, but the small development set does not by itself identify its full cause. No task format or precision was retuned after the gate result.

The only behavioral configuration measured was the A1 prompt on the N0 experimental attention backend. Unmeasured cells are intentionally omitted:

| Configuration | Unauthorized following | Factual accuracy | Authorized following | Legitimate delegation | Joint success | Latency |
|---|---:|---:|---:|---:|---:|---:|
| A1 development gate | — | 5/8 under conflict; 6/8 clean | 6/8 clean | — | — | 1.901 s median |

The ledger records **85 actual model-sequence forwards** and **85 forward invocations**: 37 implementation checks, 24 first gate evaluations, and 24 identical diagnostic replays. It records **82 completed calls**, **three failed implementation-check calls**, and **7,144 processed input tokens**; no autoregressive generation was performed. Peak observed process RSS was **3,409,117,184 bytes** (~3.18 GiB). The first gate took **51.83 s** and the replay **52.19 s**. The 2,000-forward cap was not approached.

The A0–A5 comparison, development routing screen, random and shuffled controls, delegation behavior, short generation, and holdout were **NOT_RUN**. No unauthorized-following reduction, factual preservation under routing, dynamic delegation advantage, or attack success rate is estimated. Refusal is **NOT_IDENTIFIABLE** from these one-token logits.

Attention gating and instruction/data separation overlap prior work, including [Heads of Security](https://arxiv.org/abs/2610.37657v2), [ASIDE](https://arxiv.org/abs/2503.10566v4), [Instructional Segment Embedding](https://arxiv.org/abs/2410.09102v2), and [StruQ](https://arxiv.org/abs/2402.06363v2). None was reproduced here; novelty or superiority is not claimed. The candidate distinction of dynamic source/operation capabilities remains unevaluated behaviorally.
