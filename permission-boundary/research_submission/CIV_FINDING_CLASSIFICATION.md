# CIV finding classification and novelty gate

**Scope (15 October 2026):** the published
[CIV v2](https://arxiv.org/html/2508.09288v2), the
[minimal CPU reproducer](civ_audit/reference.py), and the official-code
inspection documented in [CIV_IMPLEMENTATION_AUDIT.md](CIV_IMPLEMENTATION_AUDIT.md).
The strongest established finding is about the **printed mathematical
specification and proof step**. It is not a demonstrated deployed-model
prompt-injection vulnerability.

| Requested classification | Supporting evidence | Verdict at this audit |
|---|---|---|
| A. Harmless notation ambiguity | A transposed mask, reversed trust scale, or fixed high-trust prefix could narrow the statement. Yet §3.1 `Score(q_i,k_j)`, §4.3 `QK^T`, and §6.1 `SYSTEM > … > WEB` align with the literal query-row reading. | **Not established as harmless.** No documented notation resolution was found in the inspected paper or author README. |
| B. Printed specification error with correct code | The pinned active mask is `query_trust >= key_trust`, matching the paper; the [CPU probe](civ_audit/author_code_probe_results.json) produces low-to-high influence. | **Not supported for this revision.** No opposite-direction correction appears in this active path. |
| C. Missing theorem assumption | In a causal decoder, placing all high-trust positions before every lower-trust position makes later low tokens unable to change those earlier high states. The pinned `create_namespace_ids` helper follows this descending order. | **Plausible intended narrowing, not documented as the theorem's condition.** This is a causal-prefix property; it does not secure future outputs from readable content. |
| D. Implementation/specification divergence | The pinned active mask matches the printed comparator and query/key orientation. Position and cache handling in that path do not implement all of the paper's described semantics. | **No divergence in mask direction; other correspondence gaps exist.** They were not tested as security failures. |
| E. Demonstrated security-property violation | [Formal analysis](CIV_FORMAL_ANALYSIS.md), [reference tests](civ_audit/test_reference.py), and a [pinned author-class probe](civ_audit/author_code_probe_results.json) show lower-to-higher attention influence with low-before-high ordering. | **Yes for the printed universal implication and the tested class path under those conditions; no deployed or attacker-reachable CIV violation established.** |

The printed discrepancy is concrete: §4.3 permits a higher-trust query to
read an earlier lower-trust key, while the §6.2 proof sets that edge's weight
to zero. [The stored reference output](civ_audit/reference_results.json)
shows the permitted matrix and changed higher-trust state; the reverse
inequality and high-prefix controls behave differently. The reference has
one synthetic head and fixed positions. It is a counterexample to a stated
*universal implication*. The separate pinned author-class probe tests an
actual CIV attention implementation with synthetic weights, but neither test
reproduces its pretrained Llama/Mistral results or attack-success numbers.

## Correction and related-work search

The [arXiv version record](https://arxiv.org/abs/2508.09288v2) lists v1 and
v2, with no later revision shown on 15 October 2026. A bounded search for
`2508.09288` combined with erratum, correction, inequality, mask, critique
and counterexample found no authoritative public correction of this exact
edge direction. The [author repository](https://github.com/ayushgupta4897/Contextual-Integrity-Verification)
README's displayed `query_trust >= key_trust` rule points in the same
direction as v2. The pinned author's source predates v1 and retains that
direction. The GitHub issues API returned an empty public issues/PR list at
the audit date; this does not rule out private, deleted or unindexed
discussion. Bounded search silence is not evidence of novelty.

General concerns about CIV's proof and labeling appeared in an
[AI-only public review](https://pith.science/paper/2508.09288) dated
5 August 2026. It does not document this exact inequality discrepancy,
and it is not used here as mathematical authority. Established information-flow
work already distinguishes integrity, confidentiality and controlled release:
[Myers and Liskov §3](https://www.cs.cornell.edu/andru/papers/iflow-sosp97/node3.html)
is a direct primary treatment. [Tiwari et al., USENIX Security
2024](https://www.usenix.org/conference/usenixsecurity24/presentation/tiwari)
also predates any claim that transformer information-flow restrictions are
new, though it addresses a different domain. [Untrusted Content Masking
v1](https://arxiv.org/html/2607.05277v1) states separate trust-boundary
conditions and distinguishes control-flow protection from data used in
selection. None of these sources validates CIV's exact printed theorem or
establishes priority for this audit.

## Consequence and publication judgment

The immediate consequence is **assurance clarity**: the published mask cannot
support the published universal lower-to-higher derivative claim without
another premise or a different implementation. The pinned author class uses
the printed rule and admits the two-token influence. A meaningful security finding
requires showing that the affected state is within the promised observable
and reachable by the stated adversary; readable source influence on a
lower-trust output by itself does not meet that bar.

An undocumented printed contradiction can support a precise correction or
small reproducibility note. Reversing one comparator is not a novel defense
mechanism, and conventional causal-prefix independence is not a new theorem.
A full research paper would need a consequential official-code result,
broader claim-to-code failure class, or new formal method established against
closest prior work. Neither search absence nor this two-token reference
proves such novelty.
