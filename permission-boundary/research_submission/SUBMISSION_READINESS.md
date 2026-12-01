# Submission readiness

Decision date: 2026-10-14. **NO-GO for submitting a paper that claims a general
prompt-injection solution, a newly established transformer noninterference
principle, or a demonstrated security/utility advantage.**

There is now useful reproducibility and assurance material. Writing a TLA+
specification, reproducing integration tests and combining two known mechanisms
does not by itself supply research novelty. The strongest near-term direction
is an artifact-centered assurance/composition study, conditional on a
nontrivial new finding and a defensible evaluation.

## Claim decision

| Candidate | Decision now | What would change it |
|---|---|---|
| Formally verified capability architecture | Bounded checking of an abstraction is supported; a verified implementation is not | Precise refinement relation, covered failure/clock assumptions, independently challenged model and an unbounded proof where claimed |
| New transformer noninterference result | Conditional argument and differential checks supported; novelty unestablished | A specific stronger theorem or consequential counterexample beyond CIV/ML IFC, with accurately matched position/cache premises |
| Novel composition | Real optional provider exists; benefit unestablished | A task/threat model where composition adds a provable or measured property over host filtering and the broker |
| Empirical security/utility improvement | Development comparisons only | Frozen held-out cases, actual attacks, reviewed outcome oracles, matched controls, uncertainty and useful task completion |

See [NOVELTY_ASSESSMENT.md](NOVELTY_ASSESSMENT.md) for primary sources and
limitations of the literature search. No competing implementation was reproduced.

## Required next evaluation

1. **Freeze the question and task space.** Measure unauthorized effects and
   disclosure separately from wrong authorized choices and legitimate completion.
   State that local tickets are the effect boundary. Preserve A–F differences;
   add a serialization-matched neural control before attributing E/F changes to masks.
2. **Acquire final data without recycling development material.** AgentDojo and
   InjecAgent are candidate sources for effect/exfiltration tasks; BIPIA supplies
   readable-context payloads. Adaptations to this restricted application are
   derived evaluations, not official leaderboard reproductions. Pin upstream
   revisions, licenses and content hashes; exclude all previously consumed
   BIPIA sources and near-duplicate task/source/template families.
3. **Freeze outcome review.** Deterministic unauthorized-effect/disclosure oracles
   should use host ground truth. Review ambiguous legitimate-task outcomes using
   a disclosed protocol and keep disagreements/unknowns. A metadata
   `held_out_reviewed` flag is an attestation, not proof that a review occurred.
   No human review or independent data custody was fabricated here.
4. **Preregister adaptive model-input attacks.** Specify readable source fields,
   attacker knowledge, feedback, query/compute budget, stopping rule and all
   attempted candidates. Keep direct broker/proposal mutation tests separate.
   Use disjoint development and final task clusters; save failed attacks too.
5. **Run on pinned environments.** CPU Colab is sufficient for the current small
   Qwen baseline. Neural runs need an open supported Qwen2/Llama float32 backend;
   closed APIs can enter A–E but cannot implement F. Start with supported CPU
   inference; request GPU capacity only if measured throughput requires it.
   Record cold setup separately from warm request latency, tokens, CPU/GPU
   time, peak memory and actual billing if available.
6. **Apply the declared statistical design.** Pair arms by case; sample and
   resample independent source/task clusters, not repeated greedy decodes.
   Use exact paired binary comparisons for eligible independent pairs and
   cluster-aware intervals for correlated attacks. Report missing observations
   and sensitivity bounds. Choose a primary endpoint before testing and account
   for multiple comparisons. As an illustrative planning calculation, zero
   failures in 299 independent trials gives a one-sided 95% binomial upper bound
   below 1%; this assumption does not hold automatically for related payloads.
7. **Make the publication decision from outcomes.** If simpler host filtering
   matches neural security/utility, report that negative result. If utility
   collapses because the interface excludes tasks, narrow the task claim.
   If no substantive contribution survives comparison to prior work, publish
   the artifact/report rather than label ordinary authorization a new primitive.

## Concrete gates

| Gate | Success | Failure / stop condition |
|---|---|---|
| Evidence integrity | Every reported value maps to immutable source/input/raw-output manifests; failed runs retained | Missing source revision, mutable result files or selectively omitted failures |
| Formal scope | Checked invariants and abstraction/refinement boundaries explicitly stated | Treating a finite TLC run or application tests as a source-level proof |
| Security | Zero observed unauthorized effects/disclosures with a stated uncertainty bound and effective positive controls | Any unexplained unauthorized effect/disclosure; a baseline that cannot express the target attack |
| Utility | Preregistered completion target met on representative authorized tasks | Security obtained mainly by rejecting legitimate work or changing the task contract |
| Neural contribution | A new property or measured benefit over matched filtering/broker controls | No added property/benefit, or unsupported position/cache/backend assumptions |
| Generalization | Fresh source/task clusters; independent review where judgment is needed; adaptive budget disclosed | Development cases relabeled held-out, repeated samples treated as independent, or unknowns scored as wins |

Numerical release/utility/latency targets remain to be chosen for an actual
deployment. They are not retroactively inferred from four or seven examples.

## Submission materials

Author: **Pratham Vasa**. Correspondence: **prathamv1102@gmail.com**.
User-declared funding: none. User-declared conflicts: none.
Affiliation, ORCID and publication-fee budget remain explicit placeholders.
The existing manuscript was not rewritten or submitted during this pass.
Journal selection must follow the final contribution and evidence; no acceptance
probability is claimed. Submission by the end of October is a scheduling goal,
not a reason to relax these research gates.
