# CIV printed-rule formal analysis

**Scope (15 October 2026):** the equations printed in [CIV arXiv
2508.09288v2, §§3.1, 4.3, 6.1–6.2](https://arxiv.org/html/2508.09288v2).
This is a mathematical audit of the published rule. The separately pinned
author-code test is in [CIV_IMPLEMENTATION_AUDIT.md](CIV_IMPLEMENTATION_AUDIT.md).
Neither test establishes pretrained model outputs or attacker success.

## Definitions with the paper's orientation

The paper orders trust as `SYSTEM > USER > TOOL > DOC > WEB`. Let
`T_i` be token `i`'s trust, `Q=H W_Q`, `K=H W_K`, `V=H W_V`, and
`L=QK^T/sqrt(d_k)`. Therefore row `i` of `L` is **query `i`** and column
`j` is **key `j`**. Softmax normalizes each query row; attention output at
`i` is a weighted sum of the value vectors at its permitted keys. §3.1 also
writes the rule as `Score(q_i,k_j)`, independently confirming this orientation.

§4.3's printed mask is

```text
M_ij = 0      if T_i >= T_j
     = -∞     if T_i <  T_j
L' = L + M; attention = softmax(L') V
```

For a causal decoder, combine this with `j <= i`. A high-trust query may
therefore read a lower-trust key at an earlier or equal position. Conversely,
a lower-trust query may not read a higher-trust key. No index transposition is
made in the reference model. The paper's §4.3 rule and §3.1 score rule have the
same direction.

§6.2 claims for every lower-trust `p` and higher-trust `q` that
`∂H_q^(N)/∂e_p = 0`. Its induction says the attention coefficient
`α_qp = 0` when `T_p < T_q`. The printed rule instead permits the
`(q,p)` entry because `T_q >= T_p`. The claim about `α_qp` does not
follow from that rule. The paper also states a confidentiality goal in §3,
but this derivative theorem is about **lower-to-higher integrity flow**;
it is not automatically a secrecy theorem for higher-to-lower outputs.

## Minimal conditional counterexample

Consider two positions: lower-trust `p=0`, higher-trust `q=1`, with
`T_p=10 < T_q=100`. Keep their labels, positions and the higher-trust value
fixed while varying only the lower-trust value. Make one causal attention
head with `Q=K=0` and `V` the identity. The high query at position 1
may attend both positions under the printed mask. Its attention weights are
`(1/2, 1/2)`; hence

```text
attention_q = (e_p + e_q)/2
∂attention_q / ∂e_p = I/2 ≠ 0.
```

A token-local residual preserves that dependence. This refutes the
**unqualified implication** “printed rule ⇒ §6.2's universal theorem” in
the specified one-layer setting. It also directly contradicts the proof
step requiring `α_qp=0`. This is a conditional mathematical counterexample:
it requires a lower-trust token before a higher-trust one. It does not establish
that CIV's implementation admits that order, that a released model has these
weights, or that an attacker can cause a policy violation.

The [CPU reference](civ_audit/reference.py), its
[paired-input output](civ_audit/reference_results.json) and
[five tests](civ_audit/test_reference.py) instantiate the construction with
fixed position embeddings `(0, 0.25)`. Values `(1, 7)` and `(9, 7)`
give printed-rule higher-trust states `11.375` and `15.375`; the finite
difference divided by the low-value change is `0.5`. The permitted matrix,
with query rows and key columns, is `[[1,0],[1,1]]`.

## Alternative interpretations and consequences

| Interpretation | High-query/low-key edge | Does the stated lower-to-higher property follow? | Other cost or caveat |
|---|---|---|---|
| Literal `T_i >= T_j`, `i` query, `j` key | Permitted if low key is causal | No, for arbitrary layouts | Blocks higher-to-lower reads; does not force later generated text to obey policy |
| Reverse inequality `T_i <= T_j` | Denied | Yes, under token-local layers, fixed labels/positions and complete masking | Allows lower-trust queries to read higher-trust keys, so the separate confidentiality goal needs another control |
| Swap the meanings of `i,j` in the mask only | Denied | Same as reversed inequality if the matrix is transposed before `QK^T` softmax | Conflicts with the displayed `QK^T` and `Score(q_i,k_j)` conventions; no documented swap established yet |
| Keep printed rule, force every high-trust position before every lower-trust position | Causal mask forbids low-to-high reads | Yes for the fixed **earlier high-position states** under a causal token-local decoder | This narrower result comes from causality and does not constrain later lower-trust or output positions |
| Interpret larger `T` as lower trust | Could reverse the apparent flow | Not under §6.1's explicit `SYSTEM > … > WEB` ordering | Would require changing another printed premise |

The weakest **structural** condition for the claimed independence across all
weights is that no directed computational path from `e_p` reaches `H_q^(N)`.
At attention edges, this means every low-to-high key-to-query path must be
masked or ruled out by fixed causal order. Token-local embeddings, position
handling, residuals and FFNs, plus sound cache enforcement, are additional
conditions needed to lift the graph argument through layers. An accidental
zero weight or cancellation for particular model parameters would be weaker
empirically but would not prove the universal theorem. The optional token-local
gate and HMAC authenticity do not delete a permitted attention edge.

If all system-prefix states precede untrusted suffix tokens, later data cannot
rewrite that prefix's states even without CIV's trust mask. Later generated
tokens can still attend allowed lower-trust data and change, depending on
their labels and the rule. Thus fixed-prefix state integrity, output
noninterference and prompt-injection resistance are three different claims.
The published source does not specify enough here to equate them.

## Classification of what is known

- **Proven about the printed mathematics:** with query rows and key columns,
  the §4.3 mask permits the edge that §6.2's proof says has zero attention.
  The two-position reference checks this precise interpretation.
- **Conditional counterexample:** a lower-trust key placed before a
  higher-trust query can influence that query under the printed rule.
- **Notation ambiguity:** an unstated transposition or reversed comparator
  could represent a different intended mechanism. §3.1 and `QK^T` favor
  the literal row-query reading, but implementation behavior must be checked.
- **Verified for one pinned author-code path:** its active pre-softmax mask
  follows the printed direction, and a two-token CPU probe exhibits the
  permitted influence; see the [implementation audit](CIV_IMPLEMENTATION_AUDIT.md).
- **Unresolved:** enforced full-application token layouts, output trust
  labels, backend/cache behavior, and any private correction. None of these
  is inferred from the small reference model.
