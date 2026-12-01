# CIV research decision

**Decision (15 October 2026): NO-GO for a consequential or novel full-paper
claim on the current evidence.** A narrow, reproducible specification/proof
correction is supported. Do not run large evaluations on this hypothesis yet.

## Strongest established finding

[CIV v2](https://arxiv.org/html/2508.09288v2) prints
`(M_mask)_ij=0` when `T_i >= T_j`, with `QK^T` making `i` the query and
`j` the key. Its §6.2 proof nevertheless sets `α_qp=0` for a lower-trust
`p` and higher-trust `q`. The mask permits that edge when `p` precedes `q`.
The pinned [author implementation](CIV_IMPLEMENTATION_AUDIT.md) uses the same
comparator and query/key orientation. This is a real contradiction between
the **unqualified universal theorem and its displayed proof step** and the
rule, conditional on allowing low-before-high positions. It is not, on this
record, an attacker-reachable vulnerability or a refutation of the author's
reported prompt-injection benchmark results.

The minimal witness has a causal two-token sequence `[WEB(20), SYSTEM(100)]`,
zero Q/K and identity V. The SYSTEM query assigns weight `1/2` to WEB and
`1/2` to itself. With SYSTEM fixed at 7, changing WEB from 1 to 9 changes
its attention output from 4 to 8. The [pure CPU reference](civ_audit/reference.py)
also checks reversed comparator and high-prefix controls, with fixed
positions and inspectable matrices. The [author-code probe](civ_audit/probe_author_code.py)
reproduces the direction in the pinned `CIVAttention` class with no model
weights. The author's standard namespace helper puts SYSTEM before lower
sources, so ordinary helper-created prompts do not instantiate this layout.

## Evidence and reproduction

| Claim | Primary evidence | Limit |
|---|---|
| Printed rule and theorem conflict | [Versioned arXiv v2](https://arxiv.org/html/2508.09288v2), §§3.1, 4.3, 6.2; [source audit](CIV_SOURCE_AUDIT.md) | Could have an unstated layout assumption |
| Conditional mathematical counterexample | [Formal analysis](CIV_FORMAL_ANALYSIS.md), [reference code](civ_audit/reference.py), [five tests](civ_audit/test_reference.py), [saved output](civ_audit/reference_results.json) | Synthetic one-head model |
| Pinned active code has same edge | [Author source at commit `b72e7c0`](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L314-L436), [probe output](civ_audit/author_code_probe_results.json) | Class-level synthetic weights, not full generation |
| Normal helper puts high trust first | [Pinned helper](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1761-L1797) | Other call paths not exhaustively audited |

From the repository root, run:

```sh
python3 -m unittest discover -s permission-boundary/research_submission/civ_audit -p 'test_reference.py'
python3 permission-boundary/research_submission/civ_audit/reference.py
git clone https://github.com/ayushgupta4897/Contextual-Integrity-Verification.git /tmp/civ-author-audit
git -C /tmp/civ-author-audit checkout b72e7c0a199df1841471f2f4d8883ef60c3cdf30
python3 permission-boundary/research_submission/civ_audit/probe_author_code.py /tmp/civ-author-audit
```

The last command requires installed Torch 2.6.0 and Transformers 4.57.6;
it fails on a different author-code commit. Recorded outputs are in the
linked JSON files. The probe's direct class input bypasses the standard
source-order helper; this is deliberate for theorem testing, not evidence of
an attacker-controlled ingress.

## Novelty and consequence gate

No authoritative public erratum for this exact inequality was found in the
versioned arXiv record, author README, or the public GitHub issues API on the
audit date. This bounded result does **not** establish priority or novelty.
Classical [decentralized information-flow control](https://www.cs.cornell.edu/andru/papers/iflow-sosp97/node3.html)
already separates integrity from confidentiality; a causal high-trust-prefix
noninterference fact is standard, and flipping one comparator is not a novel
firewall. A precise correction or short reproducibility note could be useful
if the author confirms the intended quantification. The gap cannot presently
justify a full research contribution, a CVE-style security claim, or an
assertion that CIV fails under its standard input construction.

The scientific next gate, if pursued later, is to establish a *reachable*
lower-trust-before-higher-trust case in the actual supported workflow and
show a promised security observable changes, or to document a broader class
of claim-to-implementation failures with clear prior-work comparison. Absent
that evidence, stop here under the user's consequence/novelty stop condition.
No expensive pretrained or benchmark evaluation was run.
