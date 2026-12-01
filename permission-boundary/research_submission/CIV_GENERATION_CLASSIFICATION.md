# CIV generation classification

**15 October 2026 — C. Public-interface computational influence without
demonstrated security consequence.** The bounded paired test confirms that
WEB content influences the locally USER80-labeled generated representation
in the tested public CIV generation path. The same generated token, fixed
positions/labels/parameters, observed nonzero attention weight and
single-edge deletion control distinguish this from a merely possible edge
or an internal-attention-only witness.

## Evidence supporting C

At pinned revision
[`b72e7c0a199df1841471f2f4d8883ef60c3cdf30`](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/tree/b72e7c0a199df1841471f2f4d8883ef60c3cdf30),
the public `generate_with_civ` call accepts the initial helper labels
`[100,20]`. On the second pass its active attention uses `[100,20,80]`.
Changing only the WEB token changes the generated position's final hidden
state by a maximum absolute component difference of `0.51050568` and its
next-token logits by `0.05105054`. Both calls naturally generate token12
at the compared position. The original SYSTEM-prefix state stays identical.
The corresponding differences are exactly zero when the specific WEB→USER
edge is removed in a separate control.

The [differential report](CIV_GENERATION_DIFFERENTIAL.md),
[executable test](civ_audit/generation_differential/probe.py) and
[complete tensors/results](civ_audit/generation_differential/results.json)
record the controls, source/dependency pinning and numerical comparisons.
The primary author path is unchanged; only counterfactual arms use the
separately identified reference attention module. Model parameters are a
fixed synthetic fixture, not pretrained weights. No remote attack was run.

## Published-property coverage: why D is not asserted

[CIV v2 §6.1–6.2](https://arxiv.org/html/2508.09288v2#S6) defines a fixed
input sequence and states `T_p < T_q => partial H_q^(N) / partial e_p = 0`.
Its explicit observable is the final hidden state, not next-token logits,
generated text, or an application action. It does not explicitly exclude a
generated-prefix token when that token is subsequently processed as an
input. That absence of exclusion does not by itself establish the guarantee's
applicability to the full runtime observed here.

In particular, [§4.1](https://arxiv.org/html/2508.09288v2#S4.SS1) assigns
generated tokens the minimum trust of their causal history. A generated
position following the WEB20 context should therefore have trust20 under
that specification. The observed USER80 padding does not implement that
rule. Under conforming trust20 labels, WEB20→generated20 is same-tier flow,
so the theorem's strict `T_p < T_q` premise would not apply to this pair.

At the second fixed forward, the experiment demonstrates failure of the
analogous independence property **using the implementation's actual labels**:
WEB20 and generated-USER80, identical query embedding, differing only in
WEB embedding. That is a precise implementation-level computational finding.
It is not an unqualified refutation of a theorem for the complete specified
architecture, because generated trust propagation and other implementation
assumptions differ. Finite differences establish nonconstancy; this audit
does not report an automatic-differentiation measurement or claim a
machine-checked derivative proof. The earlier printed-rule counterexample
remains separately preserved.

## Classification table

| Class | Decision and reason |
|---|---|
| A. No influence in supported workflow | Rejected for the tested public-library configuration: the final hidden state and logits differ. |
| B. Influence only in internal reference model | Rejected: the unchanged author wrapper and attention path reproduce the influence. |
| C. Public-interface computational influence without demonstrated security consequence | **Selected.** Evidence is a controlled CPU witness with traced attribution. |
| D. Public-interface violation of a precisely stated published noninterference property | **Not asserted.** Runtime-label independence fails, but conformity to the published generated-trust assumptions is absent; guarantee coverage is qualified. |
| E. Demonstrated attacker-relevant security consequence | **Not established.** No attacker objective, forbidden disclosure/action, harmful text or SYSTEM-prefix compromise was demonstrated. |

## Stop decision and limits

The original ordering violation does have a computational consequence in
this fixture, so the no-influence stop condition does not apply. The paper
does not explicitly exclude generated-prefix hidden states, but its trust
propagation rule prevents assigning this pair the tested strict trust order
in a conforming execution. The checked paper, README and code do not
document this exact public-runtime differential; no exhaustive originality
claim is made.

An external adversary's ability to choose lower-trust content and obtain a
security-relevant result has not been established. The construction fixes
weights to make causal attribution inspectable, uses empty original USER
content, cache-disabled eager attention and two generation steps. It is
not evidence that a deployed model or application behaves harmfully.
Reversing the mask is a directional control, not a validated production fix.

Stop at C. No pretrained-model benchmarks, broader attack campaign,
vulnerability claim or author-code modification follows from this result.
Existing evidence remains intact; new artifacts are separately hashed in
[CIV_GENERATION_SHA256SUMS](CIV_GENERATION_SHA256SUMS).
