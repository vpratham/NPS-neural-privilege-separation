# NPB-Neural finite-model argument

## Observable and equivalence relation

Let `P` be a fixed host-selected token layout, with `r_i = 1` for readable
tokens and `0` for denied tokens. The observable is the sequence of logits (or
greedily selected tokens) at readable response positions. Two requests are
**secret-equivalent** when they have the same model parameters, tokenizer,
public tokens, host policy, source identities and order, readable layout,
fixed denied-slot allocation, generation history, and public logical positions;
they may differ only in values assigned to denied-token slots.

The desired finite-model property is:

`secret-equivalent(x, x') => observable(x) = observable(x')`.

This excludes timing, memory use, request rejection, tokenization failure,
resource exhaustion, and any host side channel. It does not say that readable
text cannot influence the model.

## Semantics and assumptions

For every layer and head, a query at position `i` may attend key `j` iff

`j <= i and ((r_i and r_j) or (not r_i and i = j))`.

Masked scores have exact probability zero: `softmax(-infinity) = 0`; every row
has at least one allowed key. Q/K/V, RoPE, output projection, residual add,
normalization, and MLP are otherwise deterministic. Normalization and MLP are
tokenwise: no batch, sequence, or cross-token statistic is used. Dropout is off.
No cross-token operation outside masked attention is present.

For RoPE, a readable token is assigned its rank among readable tokens, not its
physical index. Denied sources have a fixed host-controlled token-slot budget,
so changing denied *contents or length within a slot* cannot shift a readable
position or select a different sequence shape. Policy-prefix K/V is fixed before
request processing and is treated as readable only through its fixed values.

The cached implementation must append exactly one K/V state per layer in order,
retain the identical ACL for old keys, and compute RoPE from the same logical
position IDs as prefill. The cache index may remain physical only if it does not
change RoPE or permit a denied K/V read.

## Layer-by-layer argument

Base case: readable input embeddings and their logical positions are equal in
secret-equivalent requests. Denied embeddings may differ.

Induction step: fix a readable query `i`. Its legal keys are only readable
positions `j <= i`. By the induction hypothesis their layer inputs are equal in
both requests. Thus its Q, legal K/V, finite attention scores, softmax weights,
attention output, residual, tokenwise normalization, and tokenwise MLP output
are equal. This establishes equality for every readable position at the next
layer. A denied query can depend on itself but has no edge into a readable query.
For autoregressive generation, initially the generated histories are both empty.
Equal logits imply equal next tokens under deterministic greedy decoding with a
fixed tie-breaking rule. Appending those equal readable tokens preserves the
equivalence premises. Induction over append-only cached steps therefore yields
equal generated histories; equality of those histories need not be assumed in
advance. Shared-randomness sampling needs a separate coupling specification.

This is a conditional mathematical argument about the stated transformer
semantics, **not a mechanized proof of the PyTorch/Transformers implementation**.
`reference_model.py` exercises the dependency semantics using **additive
token-local position embeddings**, one attention head and small deterministic
weights. It does not implement RoPE or reproduce Qwen/Llama numerically. The
induction covers both position schemes when readable positions are equal;
actual RoPE/cache behavior is covered separately by the pinned backend tests.

## Explicit counterexample and limits

Using physical absolute positions breaks the premise: adding a denied slot moves
later public tokens to different positional embeddings, and their output can
change even with a correct attention ACL. The reference test demonstrates this
counterexample. Finite large-negative masks, Flash/fused kernels that do not
honor a 4-D additive mask, sliding-window attention, RoPE scaling, unpadded
denied slots, batching, speculative decoding, beam/search cache transforms,
dropout, sequence-normalization, or any unmasked cross-token module each require
a fresh proof and backend tests.

The `ProtectedPolicyCache` integrity mechanism is different. It establishes
append-only ownership of a stored policy K/V prefix in its Python process and
detects mutations before a checked generation step. Ordinary causal attention
already makes a prefix representation independent of later suffixes. Neither
fact establishes that a model obeys a policy or ignores instructions in readable
evidence. A compromised host process can bypass this mechanism.
