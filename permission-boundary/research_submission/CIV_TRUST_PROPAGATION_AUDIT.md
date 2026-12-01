# CIV trust propagation audit

**15 October 2026. Classification C: specification/implementation mismatch
without demonstrated theorem violation.** In the tested public, cache-disabled
generation path, the expected generated trust is WEB20, while the effective
runtime query/key label is USER80. The result is an implementation consistency
finding. Neither an attacker-relevant effect nor a new formal guarantee is
established.

## Sources and exact specification

Source of record: Aayush Gupta, *Can AI Keep a Secret? Contextual Integrity
Verification: A Provable Security Architecture for LLMs*,
[arXiv:2508.09288v2](https://arxiv.org/abs/2508.09288v2), revised
18 August 2025. The following extraction preserves its symbols; the
minimum calculation below is explicitly an audit interpretation, not a
new equation attributed to the paper.

| Item | Published statement/notation | Source |
|---|---|---|
| Token labels and states | `X=(x_0,…,x_{ℓ−1})`, `E=(e_0,…,e_{ℓ−1})`, `T=(T_0,…,T_{ℓ−1})`; `SYSTEM > USER > TOOL > DOC > WEB`; `H^(0)=E` | [§6.1](https://arxiv.org/html/2508.09288v2#S6.SS1) |
| Source binding | `tag_i = HMAC-SHA-256_K(x_i ∥ T_i ∥ i)` | [§4.2](https://arxiv.org/html/2508.09288v2#S4.SS2) |
| Generated trust | “Generated tokens inherit the minimum trust encountered in their causal history.” | [§4.1, item4](https://arxiv.org/html/2508.09288v2#S4.SS1) |
| Attention eligibility | `Q=HW_Q`, `K=HW_K`, `V=HW_V`, `L=QK^T/√d_k`; `(M_mask)_ij=0` if `T_i≥T_j`, otherwise `−∞`; `L′=L+M_mask` | [§4.3](https://arxiv.org/html/2508.09288v2#S4.SS3) |
| Protected observable | `T_p<T_q ⇒ ∂H_q^(N)/∂e_p = 𝟎` | [Theorem1, §6.2](https://arxiv.org/html/2508.09288v2#S6.SS2) |
| Proof premises | Position-local FFN/residuals; attention is the cross-position channel; the proof asserts `α_qp=0` for `T_p<T_q` | [§6.2 proof](https://arxiv.org/html/2508.09288v2#S6.SS2) |

No symbolic recurrence, precise causal-history set, or cache-specific
exception accompanies the propagation sentence. The theorem defines hidden
states for fixed input positions; logits and application actions are not
its stated observables. The threat model excludes server/key compromise;
the separate authenticity theorem assumes secure HMAC. [§§3,6.3](https://arxiv.org/html/2508.09288v2#S3)

For this witness, WEB is both in the causal prefix and an observed
computational contributor. Taking the minimum of encountered labels
`[100,20]` gives **20**. This conclusion does not require inventing a
history-pruning policy. Numerical label values are verified against the
pinned implementation's `TrustLevel` enum. The paper's overloaded use of
`ℓ` is retained; the audit does not silently reverse the mask inequality.

## Pinned implementation and active assignment

Repository: [`ayushgupta4897/Contextual-Integrity-Verification`](https://github.com/ayushgupta4897/Contextual-Integrity-Verification).
Revision: **`b72e7c0a199df1841471f2f4d8883ef60c3cdf30`**, commit timestamp
8 August 2025 23:56:55 +05:30. `civ_core.py` SHA-256:
`36a09bf1491a034075537e10924f3c9635ecd6dd8e5d171daa5f90e66b2fb131`.
The temporary checkout was restored from upstream at the same revision;
its source hash matches the earlier evidence. The revision predates the
paper and is not established as the exact experiment revision.

| Stage | Exact pinned source | Observed behavior |
|---|---|---|
| Initial labels | [45–52](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L45-L52), [1761–1822](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1761-L1822) | Helper appends role blocks in descending trust and returns a list. SYSTEM+WEB produces `[100,20]`. |
| Generation entry | [1703–1708](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1703-L1708) | `generate_with_civ` clones the labels into `_current_namespace_ids`. |
| Label forwarding | [1646–1672](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1646-L1672) | Current labels are stored on decoder modules. No minimum is computed here. |
| Active dispatch | [188–202](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L188-L202) | Presence of SYSTEM selects `_selective_presoftmax_civ_attention_forward`, independently of `use_cache`. |
| Actual generated label | [359–375](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L359-L375) | Short query/key label vectors are padded with `TrustLevel.USER.value`, namely80. This is the exact assignment responsible for the witness. |
| Attention mask | [382–415](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L382-L415) | Query rows use `query_trust >= key_trust`; forbidden logits are masked before softmax. |
| Intended update hook | [1711–1739](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1711-L1739) | Hook is registered, but appends a label only if `_last_generated_trust` exists. Registration does not establish that an update occurs. |
| Minimum-trust writer | [1114–1140](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1114-L1140) | `_apply_pre_softmax_trust_mask` computes a minimum and sets `_last_generated_trust`. Its caller is the unselected `_civ_attention_forward` at [1031](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1031). |
| FFN and residual labels | [1433–1445](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1433-L1445), [1538–1550](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1538-L1550) | These paths independently pad new positions with USER80 too. |

**Runtime evidence:** with caching disabled, the public wrapper makes a
second full-sequence pass of length3 while its stored namespace is still
length2. The active attention locally creates `[100,20,80]`; it does not
update the stored namespace to a propagated `[100,20,20]`.

The README [line335](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/README.md#L332-L336)
claims generated-token propagation. Inline comments describe USER padding,
but neither the inspected paper nor README reconciles that fallback with
the minimum rule or documents it as an applicable alternative contract.
Describing an implementation branch is not a specification of equivalent
semantics. Implementation classification: **C, deviates from the printed
rule in the tested path**; no stronger conclusion about all versions follows.

## Cache-enabled path: static boundary

The active method accepts `past_key_value` and `cache_position`, but
[335–336](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L335-L336)
computes key length from current states, without consuming the old cache.
With `use_cache=True`, [424–434](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L424-L434)
returns newly computed K/V without a trust vector. This flag does not
select the other method containing cache-label handling and the minimum
writer. The unselected method's [939–998](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L939-L998)
cannot establish active-path compliance.

If a backend supplies one incremental query but the wrapper retains the
full initial labels, the active `trust_levels[:q_len]` slicing selects the
prefix's label rather than indexing by cache position. This is a **conditional
source observation**, not a reproduced cached execution. Actual cache
compatibility and generated labels depend on backend integration; no
cache-enabled inference was run, and the label80 result is not extrapolated
to it. Static inspection supplies no evidence that enabling cache restores
the minimum-propagation semantics.

## Minimal semantic test

The new [probe](civ_audit/trust_propagation/probe.py) invokes the existing
unchanged public-generation probe, validates its outputs and applies an
explicit minimum oracle to the observed initial history. The source
revision/hash checks remain in that reused probe. [Saved results](civ_audit/trust_propagation/results.json)
include the entire public trace and expected/actual masks.

| Public case | Initial labels | Expected generated label | Actual query/key label | Verdict |
|---|---|---:|---:|---|
| SYSTEM + USER control | `[100,80]` | 80 | 80 | Matches this case |
| SYSTEM + WEB witness | `[100,20]` | 20 | 80 | Mismatch |

Both calls use a tiny untrained CPU Llama configuration and two greedy
generated tokens, `use_cache=False`. Python3.11.12, Torch2.6.0 and
Transformers4.57.6 are recorded. The newly generated public trace has SHA-256
`33532f50feafe72787758213a81f1d515f16c5016b3145fa9fefd653faeef63f`, exactly
matching the earlier public trace. No author function is replaced or called
directly as an internal-only witness.

## Consequences: labels, masks and representations

The semantic mismatch and the earlier information-flow result are distinct.
Keeping the **printed** comparator, compare runtime `[100,20,80]` with
the expected `[100,20,20]`. Their raw trust masks differ at `(query1,key2)`,
but that is a future key. Their combined causal masks are identical:

```text
query rows / key columns: [SYSTEM, WEB, generated]
[[1,0,0],
 [0,1,0],
 [0,1,1]]
```

Thus label correction alone does **not** remove access to WEB20 in this
minimal witness. Both generated20 and generated80 can read WEB20 under
`T_query >= T_key`. The earlier edge-deletion/reverse-comparator controls
were different interventions; their zero differences must not be credited
to minimum-label correction.

Labels can affect other cases: algebraically, a generated80 query can read
an earlier USER80 key whereas generated20 cannot. This is a mask comparison,
not an executed external attack or a measured result on a richer prompt.

The pinned residual implementation also depends on labels
([1530–1572](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1530-L1572)).
For the preserved one-layer, zero-MLP differential fixture, a separate
calculation on saved tensors reconstructs the original generated decoder
state as `0.8*(0.8*x + a)`, where `x` is its incoming embedding and `a`
its attention output. With label20 the corresponding residual gain is1,
giving `x+a`. The original reconstruction matches recorded states within
`atol=rtol=1e-6`; this is not a fresh corrected-author-model execution.

After final normalization, this label-only reference changes each case's
hidden state by at most **0.04533038** relative to its original state.
WEB A versus B still differs by **0.46517530** under label20. These numbers
come from saved-tensor arithmetic with the stated fixture assumptions,
not additional generation trials or a general model guarantee.

| Category | Established finding |
|---|---|
| Trust-label inconsistency | Expected20, effective80 through the public cache-disabled interface. |
| Computational information flow | Earlier author-path differential shows WEB-dependent states/logits; label correction does not remove the minimal witness's WEB edge. |
| Formal guarantee violation | Not established for a conforming published execution. Corrected labels make the WEB→generated pair same-tier; that pair does not meet the theorem's strict-trust premise. The printed mask/proof issue remains separate. |
| Attacker-relevant security consequence | No forbidden effect, disclosure, harmful output or attacker-reachable exploit demonstrated. |

## Reproduction, hashes and limitations

From the NPB repository root, using the existing local environment:

```sh
git clone https://github.com/ayushgupta4897/Contextual-Integrity-Verification.git /tmp/civ-semantic-source
git -C /tmp/civ-semantic-source checkout --detach b72e7c0a199df1841471f2f4d8883ef60c3cdf30
neural_state_firewall/.venv/bin/python \
  permission-boundary/research_submission/civ_audit/trust_propagation/probe.py \
  /tmp/civ-semantic-source > /tmp/civ-semantic-recheck.json
cmp /tmp/civ-semantic-recheck.json \
  permission-boundary/research_submission/civ_audit/trust_propagation/results.json
```

If the checkout already exists, verify its revision/hash instead of cloning
over it. All prior reports, probes and manifests are preserved. The new
[manifest](CIV_SEMANTIC_SHA256SUMS) covers both reports, the semantic probe
and results. The probe also verifies the prior tensor artifact hash before
using it. No pretrained benchmarks, GPU work or author-code changes occurred.
Backend/version generality, deployment reachability, signing enforcement
and cache-enabled execution remain outside the empirical evidence.
