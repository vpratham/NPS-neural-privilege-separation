# CIV final semantic decision

**Classification C — specification/implementation mismatch without
demonstrated theorem violation. Final decision: NO-GO for escalating this
finding alone into a novel full-paper, theorem-break or vulnerability claim.**
A bounded implementation-consistency report is supported and complete.

## Established result

The [specification extraction and trace](CIV_TRUST_PROPAGATION_AUDIT.md)
reconcile the propagation requirement with author revision
`b72e7c0a199df1841471f2f4d8883ef60c3cdf30`.
In the public cache-disabled generation witness, the required generated
label is20, but query/key padding assigns80. The registered update hook
does not receive the minimum-trust value on this active path. The method
that produces that value exists elsewhere but is not selected by the
attention dispatch. USER-padding comments do not supply a documented
alternative semantic contract.

The [minimal test](civ_audit/trust_propagation/probe.py) reuses the unchanged
public-interface test and saves the full [trace and semantic comparisons](civ_audit/trust_propagation/results.json).
SYSTEM+USER is a matching control (`80→80`); SYSTEM+WEB is the mismatch
(`expected20`, `actual80`). The public trace exactly matches the prior
artifact. Code and artifact hashes, dependencies and exact commands are
in the audit and [CIV_SEMANTIC_SHA256SUMS](CIV_SEMANTIC_SHA256SUMS).

## What the mismatch does not establish

The runtime label changes how the flow is classified, but does not create
the only possible WEB-read connection. For the minimal sequence, generated20
and generated80 have the same effective causal access under the printed
comparator. A saved-tensor reference calculation shows label-dependent
residual scaling can alter representation values, while WEB dependence
persists. This is different from deleting the attention edge, which was the
intervention in the earlier zero-difference control.

With minimum-propagated labels, WEB and the generated position share trust20.
The previously tested pair then does not satisfy `T_p<T_q`. The audit
therefore does not promote the existing runtime computational witness into
a demonstrated violation of an explicitly applicable published guarantee.
The earlier printed-rule/proof contradiction is preserved as its own finding.
No attacker objective or harmful application outcome has been demonstrated.

| Requested final class | Decision |
|---|---|
| A. Implementation follows specification | Rejected for the tested active generation path. |
| B. Documented alternative semantics | Not supported by the inspected paper, README or active-path contract. |
| C. Specification/implementation mismatch without demonstrated theorem violation | **Selected.** Expected/actual labels and the responsible code path are reproducible. |
| D. Demonstrated violation of an explicitly applicable formal guarantee | Not established; runtime-label mismatch is not sufficient proof of guarantee applicability. |
| E. Demonstrated attacker-relevant security consequence | Not established. |

## Novelty assessment and stop decision

The inspected [author README](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/README.md#L332-L336)
claims trust propagation; code explicitly contains USER padding and a
separate minimum-trust writer. A bounded search using `2508.09288 trust
propagation correction` and `Contextual-Integrity-Verification USER padding`
did not locate an authoritative correction reconciling these paths. This
does not establish discovery priority or rule out private/unindexed reports.
Earlier related-work and novelty limits remain in
[CIV_FINDING_CLASSIFICATION.md](CIV_FINDING_CLASSIFICATION.md).

The supported contribution is a precise correspondence audit: a public
generation path fails a stated propagation requirement, with a small
reproducer and carefully separated consequences. It does not establish a
new information-flow mechanism or enough consequential novelty for a full
research paper. A technical correction or reproducibility note may be
useful; publication acceptance is not inferred.

Stop at C. Cache-enabled behavior was inspected statically only. No
pretrained, GPU, deployment or attacker-relevant experiment was run; no
author code or previous evidence was changed. The earlier NO-GO for broader
security/publication claims is not overturned by this semantic finding.
