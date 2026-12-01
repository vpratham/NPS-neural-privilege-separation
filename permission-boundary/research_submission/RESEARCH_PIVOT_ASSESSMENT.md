# Neural Privilege Separation: research pivot assessment

**Decision (15 October 2026): PIVOT, with a narrow stop gate.** The architecture
novelty NO-GO in [NOVELTY_GATE.md](NOVELTY_GATE.md) and outcome C in
[PUBLICATION_DECISION.md](PUBLICATION_DECISION.md) remain valid. No original
neural mechanism, general prompt-injection guarantee, or submission-ready
empirical result is established. The most credible research direction is an
**assurance audit of the gap between a stated security property, the mathematical
mechanism, and its executable boundary**. A carefully matched empirical
comparison can support that study if it produces a consequential finding. Merely
running more attacks against NPB-Core would not change the novelty decision.

This is a bounded primary-source review, not a priority certificate. “Prior
work describes a mechanism” does not imply its proof, code or reported efficacy
has been independently verified here. “No matching paper found” does not prove
a topic is unexplored. No implementation code or expensive evaluation was
changed or run for this assessment.

## Where the closest work overlaps

| Proposed NPS claim | Closest inspected primary work and specific overlap | Remaining distinction, if any |
|---|---|---|
| Models have no authority to grant themselves tool effects | [CaMeL §§2–4](https://arxiv.org/html/2503.18813v1), [Fides §§4–5](https://arxiv.org/html/2505.23643v2), [type-directed separation §III-B](https://arxiv.org/html/2509.25926v2), [NCS §§IV–VI](https://arxiv.org/html/2607.15596v1) | NPB's finite ticket domain is easier to inspect, but applying capability and typed-handoff ideas to it is not a new principle. |
| Exact, one-use, reviewed authorization of an agent effect | [PACE §§4.2–4.5](https://arxiv.org/html/2608.17220v1), [Cordon §§3–5](https://arxiv.org/html/2606.17573v1), [AcquireBound Theorems 18, 20, 21 and Appendix A.1](https://arxiv.org/html/2609.14744v1), [EBL-Core](https://arxiv.org/html/2609.11596v1) | Local SQLite ticket atomicity is narrower. A source-level correctness argument or consequential counterexample might be useful; ordinary transaction use and bounded TLC are not original by themselves. |
| Hard attention labels make instructions from lower trust unable to affect higher trust | [CIV §§4, 6](https://arxiv.org/html/2508.09288v2) proposes signed labels, hard masks, cache labels and a layer argument; [Wu et al. §6](https://arxiv.org/html/2409.19091v2) and [Fides §4.4](https://arxiv.org/html/2505.23643v2) formalize agent information-flow properties. | NPB states positions and cache premises explicitly and tests selected backends. It has not proved a stronger theorem or a general instruction-obedience property. The CIV *printed* mask/theorem mismatch below merits audit, not a priority claim for NPB. |
| First systematic neural-versus-deterministic defense comparison | [AutoDojo v3 §4 and Appendix B](https://arxiv.org/html/2606.15057v3) evaluates learned filters and system defenses on common agent tasks and stratifies fully specified, parameter-open and action-open tasks. [Adaptive Evaluation of Out-of-Band Defenses](https://arxiv.org/html/2606.26479v1) and [NCS §VI](https://arxiv.org/html/2607.15596v1) also compare defense classes and separate tool or argument misuse from other harms. [CIV §5](https://arxiv.org/html/2508.09288v2) compares its mask with learned guardrails. | A **specific matched causal control** or consequential corrected conclusion could still contribute. A new A–F table, aggregate attack-success rate or outcome taxonomy alone would repeat prior work. |
| Novel stateful cache revocation or dynamic permissions | [Forgetting Without Restarting](https://arxiv.org/html/2609.04875v1) studies summaries, plans, KV cache, selective replay and counterfactual equivalence; [AcquireBound](https://arxiv.org/html/2609.14744v1) studies authority epochs and recovery; [Fides Appendix E](https://arxiv.org/html/2505.23643v2) discusses dynamic policy handling. | No genuinely unexplored revocation threat model was identified. A new certificate or stronger cost/property bound would need its own proof against these direct antecedents. |

**Mechanism distinction:** learned prompt-injection detectors, hard neural
attention masks, and deterministic host permission checks are different
interventions. A learned filter may classify readable instructions; a hard mask
can isolate denied token values; the host authorizer constrains disclosures and
effects. Comparing them on one attack-success column would merge different
security promises. The current Core-to-Neural bridge receives evidence already
filtered by Core; [NEURAL_ABLATION.md](NEURAL_ABLATION.md) records identical
outcomes on eight development cases and higher measured latency. That result
does not demonstrate population equivalence or neural benefit.

## A concrete formal-audit lead, with limits

[**CIV v2 §4.3**](https://arxiv.org/html/2508.09288v2) prints an attention rule
that permits query position `i` to read key `j` when `T_i >= T_j`, with SYSTEM
higher than WEB. [**§6.2**](https://arxiv.org/html/2508.09288v2) states that a
lower-trust token `p` cannot affect a higher-trust state `q`, and its proof
requires the attention edge from `q` to `p` to be zero. Under the printed
rule, that edge is **allowed** when `T_q > T_p`.

A two-position analytic check makes the issue precise. Put `p` before `q`
so causal attention also permits the edge. In one attention head, set
`Q = K = 0` and `V` to the identity. The query at `q` attends equally to
`p` and itself, giving attention output `(e_p + e_q)/2`. Its derivative with
respect to `e_p` is `I/2`, not zero. **This is an inference about the printed
equations, not a reproduced exploit or a proof about released weights.** An
inequality or indexing error in the paper, a more restrictive implementation,
or an enforced layout where all high-trust positions precede all low-trust
positions could narrow the practical impact. In that last layout, ordinary
causal masking already protects earlier high-trust states; later *outputs* can
still depend on readable low-trust content. The correct next question is
whether any implemented, claimed observable differs under the stated threat
model. A typographical correction alone is not a paper.

## Falsifiable hypotheses and stop conditions

### H1 — A published boundary claim fails at an implemented observable

**Hypothesis.** For at least one released inference-time or agent authorization
system, a published security property permits a concrete counterexample at the
system's *claimed* observable under its stated threat model, and a reusable
claim-to-implementation correspondence check identifies the gap. A paper
inequality mismatch alone does **not** satisfy the hypothesis.

- **Novelty relative to prior work:** conditional. CIV, Fides and Wu already
  provide formal properties; AcquireBound explicitly discusses abstraction
  obligations. A consequential, independently reproduced discrepancy or a
  transferable checking method would be the new result. Current NPB evidence
  establishes neither.
- **Required baselines:** the published specification and released pinned
  implementation; a minimal mathematically correct mask/reference monitor;
  source omission and ordinary causal behavior; at least one other relevant
  published boundary to test whether the method transfers. Respect each
  system's declared scope.
- **Minimum evidence:** write the exact two-execution or effect-trace property,
  threat model and observable; map every permission label/position/cache state
  to concrete execution; validate any counterexample in a minimal reference
  *and* a pinned released path; isolate the violated assumption; disclose a
  minimized trace and benign control. If claiming a general proof, discharge
  explicit simulation or mechanized obligations rather than counting tests.
- **Potential negative results:** the apparent contradiction is only a typo;
  the implemented mask uses the opposite rule; the claimed layout rules out
  the case; the only observable discrepancy is outside the threat model; no
  finding transfers beyond one artifact.
- **Publication risk:** high if it becomes an erratum, implementation bug
  report or retelling of established noninterference. A readable-content
  instruction following result is not automatically a violation of a
  *denied-content* noninterference claim.

**Cheap first gate:** inspect the pinned CIV mask/code and its actual input
layout; write the exact expected and observed relation on a tiny synthetic
case. Stop H1 as a research claim if the difference cannot reach a promised
observable. No pretrained run is needed to perform this gate.

### H2 — Matching permission scope changes the measured neural advantage

**Hypothesis.** A reported difference between structural neural isolation and
deterministic source omission changes materially after public inputs, proposal
vocabulary, authority, model, decoding and allowed information are matched;
any residual difference can be traced to a stated position/cache/backend
assumption or a measured resource cost.

- **Novelty relative to prior work:** weak and conditional. AutoDojo already
  compares defense families, and source omission is a straightforward
  information-flow baseline. The potential contribution is a *specific*
  corrected conclusion or reproducible operational limit of a published
  guarantee. Generic “deterministic beats neural” is not new.
- **Required baselines:** same model/provider and task contract with no
  defense; host omission; exact all-layer mask; Core without and with broker;
  Core plus mask; a serialization-matched mask control. Add a learned detector
  only for a separately declared *readable-content* question, alongside a
  prompt-only control. Do not claim its failures test denied-data isolation.
- **Minimum evidence:** first derive the predicted equivalence when allowed
  token histories, logical positions and decoding randomness are equal.
  Preregister any remaining endpoint, task scope and meaningful difference;
  compare paired clean/attack cases with independent source/task clusters and
  defense-aware attacks; measure unauthorized effects, disclosures, forbidden
  proposals, authorized-but-wrong effects, legitimate completion and cost
  separately. Validate more than one supported backend/model family, use a
  positive control for each endpoint, and report cluster-aware uncertainty and
  repeated paired timings. Preserve all exclusions and missing runs.
- **Potential negative results:** omission and masking give the same security
  and utility while masking costs more; an apparent difference disappears
  after fixing serialization; a divergence is only an unsupported backend or
  model-specific bug; matched task scope erases any claimed ranking reversal.
- **Publication risk:** very high as a standalone paper if it merely confirms
  an elementary dependency result. NPB's eight related development cases,
  fixed arm order and different E/F serialization cannot settle H2. AutoDojo
  and NCS already cover much of the broader comparison.

**Cheap first gate:** specify a case where the mask is expected to offer
*necessary* value over omission under an equal legitimate task contract. If
none exists, test omission as a baseline for H1 and do not launch the broad
six-arm campaign as a publication bet.

### H3 — A broker proof method finds a cross-boundary failure

**Hypothesis.** A reusable implementation-to-model relation spanning principal,
profile, argument/provenance binding, concurrent redemption, expiry and uncertain
completion detects a consequential failure across more than one correctly
configured agent authorization implementation, or establishes a stronger
end-to-end property with a checked proof and real implementation correspondence.

- **Novelty relative to prior work:** unestablished. Cordon, PACE, EBL-Core
  and AcquireBound already describe most lifecycle properties; classical
  reference monitors and transaction protocols predate agents. Completing
  NPB's ordinary TLA+ refinement would improve assurance but is not
  automatically original. The transferability or new failure/property is
  essential.
- **Required baselines:** NPB frozen broker and TLC model; conventional
  single-use transactional authorization; pinned available PACE, Cordon,
  EBL-Core and AcquireBound artifacts where runnable. Compare only guarantees
  each artifact actually claims. Mutation-injected faults are sensitivity
  controls, never evidence of a real vulnerability.
- **Minimum evidence:** explicit abstraction relation and environment
  assumptions; executable traces for races, clock changes, failed audit,
  lost replies and crash/recovery; independent minimized real counterexamples
  or a checked refinement proof; demonstrate at least one cross-system
  application of the method and benign utility preservation. Separate local
  ticket exactly-once from remote side effects.
- **Potential negative results:** no real failures, only existing documented
  caveats, or a method that reduces to standard transaction testing. NPB may
  prove its existing bounded property yet contribute no new theorem.
- **Publication risk:** very high scope and artifact availability risk.
  [FORMAL_ASSURANCE_GAPS.md](FORMAL_ASSURANCE_GAPS.md) lists current omitted
  states; test traces are not proof. Claiming a human approved because a digest
  matched would be unsound—the frozen broker has no durable human-review state.

**Cheap first gate:** make a side-by-side property and environment-assumption
table for NPB and the closest two available implementations. Stop if there is
no new property, reachable counterexample or reusable mapping obligation.

## Recommendation and evidence boundary

**PIVOT to H1's small claim-to-execution audit, with H2 as a matched control if
H1 survives. Keep H3 secondary.** This authorizes a focused research check,
not a conclusion of novelty. Do not resume the 175-case rerun or consume held-out
cases to rescue the old architecture claim. If H1 yields only a paper typo,
H2 yields only elementary omission equivalence, and H3 only restates standard
transaction guarantees, **STOP the research-paper claim** and publish NPB as an
engineering artifact with its limitations. GO for a substantial experiment
only after one hypothesis survives its cheap gate with a concrete new property
or consequential result and a frozen protocol.

**Evidence:** the two requested decision reports and local formal/neural audits
were read; primary papers linked above were inspected at the cited sections or
records. The CIV algebra is independently derived from the printed equations.
Existing NPB counts and limits come from [FULL_EVALUATION.md](FULL_EVALUATION.md),
[NEURAL_ABLATION.md](NEURAL_ABLATION.md) and
[FORMAL_ASSURANCE_GAPS.md](FORMAL_ASSURANCE_GAPS.md).

**Inference:** the assurance gap is the best remaining research lead because it
asks a testable question at an observable security boundary. The currently
available evidence does not establish that the lead will survive executable
validation or support a full paper.

**Unknown:** whether the CIV implementation follows the printed inequality;
whether its deployed input order admits the analytic case; whether another
released system has an analogous claim-level defect; whether a matched neural
comparison changes any published conclusion; and whether any broker method
transfers beyond NPB. No candidate can presently be called a genuinely
unexplored mechanism or threat model.

Search was bounded to primary versions and official records current on
14–15 October 2026. New direct antecedents checked for this assessment include
AutoDojo v3, Adaptive Evaluation of Out-of-Band Defenses v1, NCS v1,
AcquireBound v1, EBL-Core v1 and Forgetting Without Restarting v1.
Several are preprints; their code and empirical figures were not reproduced.
No exhaustive citation graph or independent competitor implementation audit
was performed.
