# CIV authoritative source audit

**Audited on 15 October 2026.** The source of record is Aayush Gupta,
*Can AI Keep a Secret? Contextual Integrity Verification: A Provable Security
Architecture for LLMs*, [arXiv:2508.09288v2](https://arxiv.org/abs/2508.09288v2)
and its [versioned full text](https://arxiv.org/html/2508.09288v2).
The arXiv record dates v1 to **12 August 2025 18:47:30 UTC** and v2 to
**18 August 2025 18:20:18 UTC**; v2 is the last revision listed at audit time.
This is an arXiv preprint. The arXiv record supplies an arXiv DOI; no separate
peer-reviewed publication is established by that record. The paper points to
the [author's GitHub repository](https://github.com/ayushgupta4897/Contextual-Integrity-Verification).
Paper claims and code behavior are evaluated separately.

## Exact notation and statements in v2

The paper's [§6.1](https://arxiv.org/html/2508.09288v2) defines input
`X=(x_0,…,x_{ℓ−1})`, embeddings `E=(e_0,…,e_{ℓ−1})`, token labels
`T=(T_0,…,T_{ℓ−1})`, and layer states `H^(ℓ)` with `H^(0)=E`.
Its ordered labels are `SYSTEM > USER > TOOL > DOC > WEB`. The use of
`ℓ` for both sequence length in `X` and a layer index in `H^(ℓ)` is
overloaded notation, not a resolution of the mask direction.

The paper's [§3.1 score rule and §4.3 matrix
rule](https://arxiv.org/html/2508.09288v2) are, preserving the symbols:

```text
Score(q_i,k_j) = -∞                           if T(q_i) < T(k_j)
               = q_i · k_j / sqrt(d_k)        otherwise

Q = H W_Q, K = H W_K, V = H W_V
L = Q K^T / sqrt(d_k)
(M_mask)_ij = 0       if T_i >= T_j   (permitted flow)
            = -∞      if T_i <  T_j   (forbidden flow)
L' = L + M_mask
Attention = softmax(L') V
```

`QK^T` puts query `i` in row `i`, key `j` in column `j`, and
softmax weights keys within each query row. §3.1's `Score(q_i,k_j)`
independently uses that convention. Thus the **literal printed rule** permits
a higher-trust query to read a lower-trust key. It forbids the reverse.
The HTML source does not document a transposed mask or reversed trust scale.
The paper's visual “upper triangle” caption does not override the algebra;
a trust mask is not generally triangular without a prescribed token order.

[Theorem 1 in §6.2](https://arxiv.org/html/2508.09288v2) says that for
`T_p < T_q`, the final hidden state at `q` is independent of input
embedding at `p`:

```text
∂H_q^(N) / ∂e_p = 0.
```

Its inductive attention step asserts `α_qp = 0` when `T_p < T_q`.
That assertion uses the opposite edge direction from the §4.3 mask under
the displayed query-row convention. The paper's §3 lists both lower-to-higher
integrity and higher-to-lower confidentiality goals; Theorem 1 itself is the
former derivative property. It does not state a theorem about arbitrary
future generated outputs or ticket/tool authorization.

## Assumptions actually described and unresolved

| Source location | Described premise or design element | What is not made explicit for Theorem 1 |
|---|---|---|
| §3 threat model | Remote adversary controls lower-trust USER/tool/document/web channels; server, GPU memory and HMAC keys are not compromised | Whether arbitrary interleavings of higher- and lower-trust positions are allowed |
| §§4.1–4.2 | Signed token origin/trust/position; source segmentation | Whether fixed positional embeddings or tokenizer/layout changes are included in the derivative property |
| §4.3 | Pre-softmax hard mask, broadcast over heads | A query/key transposition or a comparator change that would make its proof step true |
| §4.4 | Optional token-local FFN/residual robustness gate | A cross-token effect that would remove a permitted attention edge |
| §4.1, §5.4 | Generated-token trust inheritance and KV-cache labels are described/tested in ablation | A cache-state invariant or full generation-level induction establishing the derivative theorem through decoding |
| §5.5 | Same-tier attacks and deliberate high/low text fusion remain limitations | A stated restriction that all higher-trust tokens precede lower-trust tokens in every case |

The rendered v2 paper has sections 1–7 and references, with no separately
labelled appendix or erratum in its table of contents. The arXiv version
history lists no v3 as of this audit. These are observations about inspected
public sources, not proof that no correction or private explanation exists.
The implementation and issue-history findings are recorded separately in
[CIV_IMPLEMENTATION_AUDIT.md](CIV_IMPLEMENTATION_AUDIT.md) and
[CIV_FINDING_CLASSIFICATION.md](CIV_FINDING_CLASSIFICATION.md).

## Interpretation boundary

The literal rule, theorem and query/key convention are directly visible in
the versioned paper. Whether the rule was intended to enforce a *secrecy*
direction, whether a real runtime transposes the mask, and whether a fixed
high-trust prefix makes the theorem true for a narrower domain are separate
questions. None is silently substituted into the printed specification.
