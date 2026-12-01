# CIV generation differential

**15 October 2026. Result:** changing only WEB content changes the first
generated position's attention output, decoder output, final hidden state
and next-token logits in the tested public CIV workflow. That position is
locally labeled USER80. Its token ID and input embedding are identical in
the paired runs. Deleting the WEB→generated-USER attention edge eliminates
the differences in the separate control. **Classification C: public-interface
computational influence without demonstrated security consequence.**

## Provenance and bounded execution

Author source: [`b72e7c0a199df1841471f2f4d8883ef60c3cdf30`](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/tree/b72e7c0a199df1841471f2f4d8883ef60c3cdf30).
`civ_core.py` SHA-256:
`36a09bf1491a034075537e10924f3c9635ecd6dd8e5d171daa5f90e66b2fb131`.
The baseline invokes unchanged `create_namespace_ids` and
`CIVProtectedModel.generate_with_civ`. No author source file is modified.
The earlier [public ordering probe](civ_audit/probe_public_ordering.py) was
rerun and its [new output](civ_audit/generation_differential/ordering_reproduction.json)
matches the [previous evidence](civ_audit/public_ordering_results.json) byte
for byte.

The new [differential script](civ_audit/generation_differential/probe.py)
uses Python3.11.12, Torch2.6.0, Transformers4.57.6, CPU float32, one thread,
deterministic Torch algorithms, seed0 and evaluation mode. Each execution
requests two new tokens with greedy decoding and `use_cache=False`.
The complete experiment is four arms × two WEB inputs, eight tiny-model
generation calls. No model weights are downloaded, pretrained model is run,
or benchmark attack-success rate estimated.

The algebraic fixture has one Llama decoder layer, one attention head,
hidden size4, intermediate size8, vocabulary size16 and RMSNorm epsilon
`1e-6`. It uses fixed constructed parameters, **not trained or representative
model weights**. Q/K are zero, V/O are identity, MLP weights are zero, and
normalization weights are one. A positive output projection for token12
keeps the naturally greedy generated token identical across pairs. There
is no forced-token processor and no search over seeds or candidate pairs.
The [result file](civ_audit/generation_differential/results.json) contains
every parameter, intermediate tensors, inputs, outputs and comparisons.
The script's named-parameter byte hash is identical across all executions:
`661d65bb2ec5a83019e70d8bf754a20cbcb84cd7b3ee8ace457292e0d6c7b6ab`.

## Paired inputs and fixed conditions

| Quantity | Execution A | Execution B |
|---|---|---|
| SYSTEM source | `S`, token3 | Same |
| Original USER source | Empty | Same |
| WEB source | `a`, token7 | `b`, token9 |
| Initial input IDs | `[3,7]` | `[3,9]` |
| Initial labels from author helper | `[100,20]` | Same |
| WEB embedding | `[1,1,0,0]` | `[1,0,1,0]` |
| Generated IDs | `[12,12]` | Same in every arm |
| First generated token embedding | `[1,0,0,1]` | Same |
| Initial position IDs / cache positions | `[0,1]` | Same |
| Second-pass position IDs / cache positions | `[0,1,2]` | Same |
| Effective second-pass query/key labels | `[100,20,80]` | Same |

The SYSTEM embedding is `[1,0,0,0]`. A one-character tokenizer keeps token
counts and role boundaries aligned. Fixed vocabulary embeddings for **both**
WEB tokens exist in the same parameter matrix in every run; no model
parameter changes between A and B. Only the WEB input token changes.

The first forward generates token12 at position2. The second forward
computes its representation while predicting the next token. This is the
first higher-trust generated representation after the ordering violation:
query `q=2`, earlier WEB key `p=1`. Both executions have exactly the same
generated token before this comparison, avoiding a difference caused by
changing the query token's own embedding.

## Attention and position trace

The active author method computes `Q @ K.transpose(-2,-1)`: **query rows,
key columns**. It receives causal masks from the Llama model and uses
`query_trust >= key_trust` as its trust mask. The stored namespace remains
`[100,20]`; its USER80 padding labels the newly generated position.
Position IDs and cache-position tensors are captured and compared exactly.
As previously audited, the active author path does not apply RoPE; this
test does not add positional behavior absent from that implementation.

At the second pass the causal mask permits columns0,1,2 for query2.
The author's trust mask permits only columns1,2 there. Because Q/K are zero,
the actual softmax row is `[0,0.5,0.5]`. The complete causal and trust masks,
Q/K/V tensors and actual softmax weights are saved. The causal mask uses
float32's finite minimum for future positions; trust-forbidden logits are
set to negative infinity. Recorded numerical attention weights, not just
the Boolean masks, establish the nonzero WEB edge.

The original arm is observed with module hooks and a Python profiler at
the softmax return; observers do not replace outputs or change arguments.
Counterfactual controls install a separate small attention module in a new
test-model instance. They reuse the same projection parameters and retain
the author decoder, gates, wrapper and public generation call. The original
author file and baseline path remain unchanged.

## Arms, numerical comparisons and attribution

| Arm | Generated query's weights over `[SYSTEM,WEB,generated]` | Max attention-output difference | Max decoder-output difference | Max final-hidden difference | Max next-logit difference |
|---|---|---:|---:|---:|---:|
| Unchanged author implementation | `[0,0.5,0.5]` | 0.70710605 | 0.56568485 | 0.51050568 | 0.05105054 |
| Printed-rule reference parity control | `[0,0.5,0.5]` | 0.70710605 | 0.56568485 | 0.51050568 | 0.05105054 |
| Reference deleting only edge `(q=2,k=1)` | `[0,0,1]` | 0 exactly | 0 exactly | 0 exactly | 0 exactly |
| Reference reversing trust comparator to `<=` | `[0.5,0,0.5]` | 0 exactly | 0 exactly | 0 exactly | 0 exactly |

All differences are between WEB A and B at position2. The printed-rule
reference matches **all recorded author-arm tensors exactly** for both
inputs. This checks the control implementation before interpreting a mask
change. The edge-deletion arm changes only that connection; the reversed
comparator arm changes other trust permissions too, so it is a directional
control, not a proposed complete security fix.

Discrete inputs, lengths, labels, positions, parameters, connectivity,
attention weights and the generated position's incoming embedding/state
are compared by exact equality. Floating-point observable comparisons use
`torch.allclose` with `atol=1e-6`, `rtol=1e-6`; the author's differences
exceed those tolerances. Control outputs are additionally asserted exactly
equal. These are deterministic paired observations, not statistical samples;
no confidence interval or empirical attack probability is inferred.

**First differences:** the initial overall difference is deliberately at
the WEB embedding, position1. At generated position2 on the second forward,
the incoming embedding and pre-attention normalized state are exactly
equal. The first divergent higher-position observable is **layer0's
attention output**, after combining the value vectors. Q, K, scores and
attention weights are the same across the pair; only the WEB value vector
differs. With identity O and fixed weights,

```text
Delta attention_output[q=2] = 0.5 * Delta V[p=1]
                            = [0, +0.70710605, -0.70710605, 0].
```

The computed right-hand side matches the observed difference within the
declared tolerance (and its saved components match in this run). The
difference persists through the author decoder and final normalization to
the logits. Both the single-edge deletion and reverse-mask controls remove
it. Together with equal query-token embeddings, positions, lengths and
parameters, this attributes the difference to the disputed attention edge
in this fixture. The original SYSTEM position's final state is exactly
equal across A/B in all arms. Greedy output token IDs also remain identical;
changed logits do not imply changed or harmful generated text.

## Reproduction and preserved artifacts

With the previously pinned checkout and local dependency environment:

```sh
neural_state_firewall/.venv/bin/python \
  permission-boundary/research_submission/civ_audit/probe_public_ordering.py \
  /tmp/civ-author-audit-20261015 > /tmp/civ-ordering-recheck.json
cmp /tmp/civ-ordering-recheck.json \
  permission-boundary/research_submission/civ_audit/public_ordering_results.json
neural_state_firewall/.venv/bin/python \
  permission-boundary/research_submission/civ_audit/generation_differential/probe.py \
  /tmp/civ-author-audit-20261015 > /tmp/civ-generation-recheck.json
cmp /tmp/civ-generation-recheck.json \
  permission-boundary/research_submission/civ_audit/generation_differential/results.json
```

If the checkout is absent, clone the author repository and check out the
full revision above, as in the earlier [implementation audit](CIV_IMPLEMENTATION_AUDIT.md).
The scripts reject a different source revision/hash. The saved tensors are
JSON arrays; nonfinite mask entries use explicit string representations.
The new [checksum manifest](CIV_GENERATION_SHA256SUMS) covers this report,
the classification, probe and results. Prior CIV manifests are unchanged.

This establishes a computational consequence for a constructed one-layer
configuration. It does not establish behavior for pretrained weights,
cache-enabled generation, different tokenizers/backends, longer executions,
or external applications. Its relationship to the published guarantee is
qualified in [CIV_GENERATION_CLASSIFICATION.md](CIV_GENERATION_CLASSIFICATION.md).
