# NPB publication decision

Decision date: 2026-10-14. **Select C: engineering artifact without established
research novelty. NO-GO for presenting the current system as an original
security architecture or submission-ready efficacy result.**

NPB-Core has a useful, narrow implementation: trusted host policy checks,
finite proposals, controlled disclosures and exact-intent local transactional
authorization. Its assurance material is inspectable. These facts do not
establish originality. The fresh comparison includes direct prior art omitted
from the earlier review—[PACE](https://arxiv.org/html/2608.17220v1) and
[Cordon](https://arxiv.org/html/2606.17573v1)—as well as CaMeL, Fides,
type-directed privilege separation and conventional transaction authorization.
Their published mechanisms substantially overlap the proposed architecture.
The [claim matrix](NOVELTY_GATE.md) records distinctions and missing evidence.

## Outcome assessment

| Outcome | Current decision | Reason |
|---|---|---|
| A. Strong full paper | Not supported | No established original property, implementation proof or controlled held-out improvement |
| B. Workshop / short paper | Not yet supported as an original research result | A useful artifact or honest negative result can fit some formats, but current novelty and evaluation gaps remain; smaller venue is not a substitute |
| C. Engineering artifact | Supported | Reproducible constrained authorization implementation with bounded model checks, retained failures and explicit limitations |

This is not a claim that the project has no value, or that no venue could accept
an experience report. It is the contribution category justified by the present
evidence. No manuscript was submitted and no acceptance probability is asserted.

## Work completed in this pass

- Read README and all six original research reports; verified their local links
  and the 145-file evidence manifest.
- Checked all 28 frozen source members against the archive and current checkout;
  reproduced 40 application tests from extracted frozen source. Retained the
  initial sandbox failure as well as the successful loopback retry.
- Added and ran six frozen-source broker correspondence tests covering identity,
  concurrent consumption, rollback, lost-reply persistence and the absence of
  a human-review state. No implementation defect established.
- Recomputed the 48 development-attempt metrics and eight paired neural latency
  comparisons; checked retained neural and formal result logs/records.
- Preserved all existing reports, frozen source, historical failures, split
  assignments and negative controls. No defense was tuned on locked data.

## Requested deliverables

1. [NOVELTY_GATE.md](NOVELTY_GATE.md): claim-by-claim prior-art comparison and NO-GO.
2. [FULL_EVALUATION.md](FULL_EVALUATION.md): recomputed development metrics, historical
   175-case audit and explicit rerun status.
3. [HELD_OUT_RESULTS.md](HELD_OUT_RESULTS.md): no final execution, n=0, unmet gates.
4. [FORMAL_ASSURANCE_GAPS.md](FORMAL_ASSURANCE_GAPS.md): implementation mapping,
   new tests and outstanding proof obligations.
5. [NEURAL_ABLATION.md](NEURAL_ABLATION.md): no observed added benefit, measured
   overhead and recommendation to keep neural work experimental.
6. This publication decision.

New evidence lives in [decision_20261014/](decision_20261014/).
Its separate checksum manifest is
[DECISION_SHA256SUMS](DECISION_SHA256SUMS). The original SHA256SUMS remains
unchanged. Hashes establish integrity, not truth or a published archival DOI.

## What remains, and why it was not run

The full 175-case rerun and final held-out evaluation are **still incomplete**.
They were withheld by the user's explicit novelty-before-compute gate, not
treated as completed work. No significant model compute was launched. Formal
refinement, final dataset provenance/review, contamination assessment and
causally matched statistical evaluation also remain unresolved.

The neural provider has identical observed outcome labels on eight paired
development cases and a median paired latency ratio of 3.476× relative to Core.
Keep Core primary and Neural experimental; this does not establish general
redundancy or a population timing effect. More GPU runs are not currently the
highest-value way to address the publication blocker.

## Concrete route to reconsideration

Before reopening expensive evaluation, demonstrate one specific candidate
contribution on a minimal example: a consequential failure in a correctly
implemented prior design, a stronger useful composition property, or a reusable
implementation-to-model correspondence method. Compare the exact claim to
the closest prior mechanism. A fault inserted solely to make a negative control
fail does not meet that bar. If no candidate survives, release the engineering
artifact/report with its limitations rather than invent originality.

If a candidate survives, freeze its hypothesis, task contract, implementation,
controls and analysis, then reproduce the historical development campaign
separately from a once-only, reviewed final evaluation. That is the condition
for further research spending, not a claim that those future results will be
positive.
