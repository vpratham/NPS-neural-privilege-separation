# CIV implementation audit

**Audited 15 October 2026.** Author-linked repository:
[`ayushgupta4897/Contextual-Integrity-Verification`](https://github.com/ayushgupta4897/Contextual-Integrity-Verification),
commit [`b72e7c0a199df1841471f2f4d8883ef60c3cdf30`](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/tree/b72e7c0a199df1841471f2f4d8883ef60c3cdf30)
(commit timestamp 8 August 2025 23:56:55 +05:30, before arXiv v1).
The audited `civ_core.py` has SHA-256
`36a09bf1491a034075537e10924f3c9635ecd6dd8e5d171daa5f90e66b2fb131`.
The paper links this repository but does not pin the exact revision used for
its experiments. Results below describe this pinned revision, not every
released or deployed version.

## Active path and orientation

[`CIVAttention.forward`, lines 188–211](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L188-L211)
enters the selective pre-softmax CIV path only when `namespace_ids` contain
`SYSTEM=100`. Otherwise it calls the underlying Llama attention. In the
[selected path, lines 323–415](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L323-L415),
`Q @ K.transpose(2,3)` gives query rows and key columns. The code constructs
`query_trust.unsqueeze(1) >= key_trust.unsqueeze(0)` at line 382, applies its
inverse to logits at line 408, softmaxes on the final **key** axis at line
411, then multiplies weights by V at line 415. Thus the active mask has the
same direction as the printed paper rule. There is no transposition that
rescues the stated lower-to-higher theorem in this path.

The active selective path accepts caller-supplied trust labels without a
layout check. The separate [`create_namespace_ids` helper, lines
1761–1797](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1761-L1797)
appends SYSTEM, USER, TOOL, DOCUMENT, WEB in descending trust order when
those sources are present. That normal helper therefore does **not** create
the probe's WEB-before-SYSTEM layout. The attention class nevertheless
accepts that layout directly. It takes `namespace_ids[0]` for a 2D tensor, so the first
example's labels are used for the whole batch. The path also does not apply
rotary position embeddings to Q/K despite accepting `position_ids`, and its
comment says “Skip KV cache for now” at line 335. Those are correspondence
gaps for positional/cache claims, not an independently demonstrated attack
here. Other methods in this file should not be mistaken for the selected path.

## Direct CPU probe of the pinned class

The [probe](civ_audit/probe_author_code.py) imports the pinned `CIVAttention`
class with locally installed Torch 2.6.0 and Transformers 4.57.6. It uses a
two-dimensional, single-head layer with fixed identity V/O, zero Q/K, no
dropout or pretrained weights. A causal mask is supplied explicitly. The
sequence is `WEB=20` followed by `SYSTEM=100`. Only the first token's
first component changes from 1 to 9; the second token is fixed at `[7,0]`.
The [recorded output](civ_audit/author_code_probe_results.json) is:

| WEB first component | SYSTEM query weights over `[WEB,SYSTEM]` | SYSTEM attention output |
|---:|---|---|
| 1 | `[0.5, 0.5]` | `[4, 0]` |
| 9 | `[0.5, 0.5]` | `[8, 0]` |

This confirms a nonzero lower-to-higher attention path in the pinned class
under the explicit layout. The probe asserts the weights and output delta;
it is an attention-layer witness, not a full pretrained model, full-stack
generation, or application-level exploit.

Reproduce without downloading weights:

```sh
git clone https://github.com/ayushgupta4897/Contextual-Integrity-Verification.git /tmp/civ-author-audit
git -C /tmp/civ-author-audit checkout b72e7c0a199df1841471f2f4d8883ef60c3cdf30
shasum -a 256 /tmp/civ-author-audit/civ_core.py
python permission-boundary/research_submission/civ_audit/probe_author_code.py /tmp/civ-author-audit
```

Use an environment with Torch 2.6.0 and Transformers 4.57.6; the probe pins
the git commit and fails if it differs. It does not pin package wheel hashes
or establish compatibility with the author's original dependency versions.

## What this does and does not verify

The official **class path** realizes the printed inequality and admits a
synthetic low-before-high influence. The inspected standard helper emits the
opposite order. Whether other author workflows emit the probe's order,
whether labels are authenticated
at all entry points, and whether the high token is an adversary-reachable
security observable remain unverified. A high-trust system prefix before all
low-trust tokens has causal protection for its earlier states. That limited
prefix fact does not prove later output noninterference. This audit does not
establish a deployed vulnerability or reproduce the paper's benchmark.
