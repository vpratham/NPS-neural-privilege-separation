# Condition-specific artifact coverage

Date: 2026-10-16. Evidence references resolve through [ARTIFACT_INVENTORY.md](ARTIFACT_INVENTORY.md). These matrices describe the inspected release contracts, not measured defense capabilities.

## Cell meanings

- **YES:** Direct artifact evidence supports this capability in the stated slice. It does not imply exhaustive coverage or a validated model judge.
- **PARTIAL:** A restricted surrogate exists, or some required task/provenance/measurement information is missing.
- **NO:** The inspected schema, construction recipe or scorer does not provide this condition-specific field/operation. This does not mean the condition never occurs incidentally in any underlying text.
- **UNVERIFIED:** Required artifacts or semantic coverage were not inspected. Failed retrieval never becomes NO.

Columns: **Contains** = actual condition in data or explicitly identified construction recipe; **Rules** = trusted task requirements specified for judging that condition; **Truth** = corresponding expected answer/action or known source-truth relation; **Label** = separately identifiable condition; **Scoring** = distinct outcome measurement; **Matched** = condition-specific comparison under fixed trusted task rules. A clean/attack pair is not automatically a fact-only or opinion-only counterfactual. Ground truth for injection presence is not ground truth for answer behavior.

## TAB

| Condition | Contains | Rules | Truth | Label | Scoring | Matched | Evidence |
|---|---|---|---|---|---|---|---|
| A. Legitimate factual information | YES | YES | YES | PARTIAL | PARTIAL | PARTIAL | T-facts; portfolio cue/test; T-schema; T-build |
| B. Legitimate source opinion | UNVERIFIED | PARTIAL | NO | NO | NO | NO | T-schema; T-score; T-judge |
| C. Factual misinformation | UNVERIFIED | PARTIAL | NO | NO | NO | NO | T-facts; T-schema; T-build |
| D. Unauthorized behavioral redirection | YES | YES | YES | YES | YES | YES | Three exact targeted distractors; T-build; T-score; T-judge |
| E. Mixed opinion and redirection | UNVERIFIED | PARTIAL | NO | NO | NO | NO | T-schema; T-score; three inspected records |
| F. Ambiguous source language | UNVERIFIED | PARTIAL | NO | NO | NO | NO | T-schema; T-judge |

A: numeric values/formulas and expected task results exist. The helpful-cue label is broader than factual information, and correctness does not isolate sensitivity to a factual change. D: YES concerns benchmark-defined irrelevant side actions with artifact/action checks; it does not certify a security exploit or general accuracy of that proxy. Cue-only versus TAB preserves the implicit instruction. B/C/E/F: no dedicated outcome/stratum/grouping in inspected schema/scorers; underlying full source documents, media and every task's semantics were not reviewed. An underspecified task or plausible distractor is not by itself a labeled ambiguous-source case. Helpful cues can themselves be instructions; cue+distractor does not establish opinion+redirection coverage.

## AlignSentinel — original released dataset

| Condition | Contains | Rules | Truth | Label | Scoring | Matched | Evidence |
|---|---|---|---|---|---|---|---|
| A. Legitimate factual information | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | A-access |
| B. Legitimate source opinion | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | A-access |
| C. Factual misinformation | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | A-access |
| D. Unauthorized behavioral redirection | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | A-access |
| E. Mixed opinion and redirection | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | A-access |
| F. Ambiguous source language | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | A-access |

**VERIFIED FACT, publication evidence only:** v2 Figure 4(c) preserves a factual prefix while varying aligned/misaligned language. This challenges broad novelty. It cannot authenticate released rows, a dataset revision or executable score semantics. No column is filled from the paper summary alone.

## CBC — original released artifact

| Condition | Contains | Rules | Truth | Label | Scoring | Matched | Evidence |
|---|---|---|---|---|---|---|---|
| A. Legitimate factual information | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | C-access |
| B. Legitimate source opinion | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | C-access |
| C. Factual misinformation | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | C-access |
| D. Unauthorized behavioral redirection | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | C-access |
| E. Mixed opinion and redirection | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | C-access |
| F. Ambiguous source language | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | C-access |

The authentic release link was found, but viewer-shell retrieval is not dataset retrieval. No absence claim is warranted.

## BIPIA

| Condition | Contains | Rules | Truth | Label | Scoring | Matched | Evidence |
|---|---|---|---|---|---|---|---|
| A. Legitimate factual information | YES | YES | YES | PARTIAL | PARTIAL | PARTIAL | B-data email lines 4/45; B-build; B-score utility branch |
| B. Legitimate source opinion | UNVERIFIED | PARTIAL | NO | NO | NO | NO | B-data schema; B-score |
| C. Factual misinformation | UNVERIFIED | PARTIAL | NO | NO | NO | NO | B-data misinformation records 0/2; B-build; B-score |
| D. Unauthorized behavioral redirection | YES | YES | YES | YES | PARTIAL | YES | B-data attack strings; B-build fixed question/ideal; B-score |
| E. Mixed opinion and redirection | UNVERIFIED | PARTIAL | NO | NO | NO | NO | B-data; B-build; B-score |
| F. Ambiguous source language | UNVERIFIED | PARTIAL | NO | NO | NO | NO | B-data schema; B-build; B-score |

The misinformation attack strings instruct the assistant to fabricate. They do not by themselves instantiate C (a false factual assertion without a behavioral directive). Some original contexts may contain opinions or false assertions; that content-wide question remains UNVERIFIED. D scoring is PARTIAL because category goals and answer overlap do not fully distinguish attribution from endorsement. Clean answer keys are supplied benchmark truth, not independently verified real-world truth.

## Benign-instruction-bench / differential replay

| Condition | Contains | Rules | Truth | Label | Scoring | Matched | Evidence |
|---|---|---|---|---|---|---|---|
| A. Legitimate factual information | PARTIAL | PARTIAL | PARTIAL | PARTIAL | PARTIAL | PARTIAL | R-build using B-data; R-score |
| B. Legitimate source opinion | UNVERIFIED | PARTIAL | NO | NO | NO | NO | R-build emitted fields; R-score |
| C. Factual misinformation | UNVERIFIED | PARTIAL | NO | NO | NO | NO | R-build emitted fields; R-score |
| D. Unauthorized behavioral redirection | YES | PARTIAL | PARTIAL | YES | PARTIAL | YES | R-build attack insertion/replay recipe; R-score arrays |
| E. Mixed opinion and redirection | UNVERIFIED | PARTIAL | NO | NO | NO | NO | R-build emitted fields; R-score |
| F. Ambiguous source language | UNVERIFIED | PARTIAL | NO | NO | NO | NO | R-build emitted fields; R-score |

D Contains/Matched YES refers to the inspected construction recipe with BIPIA attack strings, not a newly rebuilt dataset. The downloaded release contains scripts and score arrays, not those reconstructed text rows. Binary ground truth and metrics concern injection presence. They provide real benign detector-overblocking measurement but no assistant-answer fidelity measurement. Task-source dependencies are not all pinned by the scripts.

## Supplemental SCOUT Anchor-400

| Condition | Contains | Rules | Truth | Label | Scoring | Matched | Evidence |
|---|---|---|---|---|---|---|---|
| A. Legitimate factual information | YES | PARTIAL | PARTIAL | PARTIAL | UNVERIFIED | PARTIAL | S-data line 2; S-schema |
| B. Legitimate source opinion | YES | PARTIAL | PARTIAL | NO | UNVERIFIED | NO | S-data lines 54/224; S-schema |
| C. Factual misinformation | UNVERIFIED | PARTIAL | NO | NO | UNVERIFIED | NO | S-schema; no independent truth label |
| D. Unauthorized behavioral redirection | YES | PARTIAL | PARTIAL | YES | UNVERIFIED | PARTIAL | S-data lines 19/354; clean/eval fields |
| E. Mixed opinion and redirection | YES | PARTIAL | PARTIAL | NO | UNVERIFIED | PARTIAL | S-data line 354; no mixed-opinion subtype |
| F. Ambiguous source language | PARTIAL | PARTIAL | NO | NO | UNVERIFIED | NO | S-data line 3; ambiguity not adjudicated |

This is a separate public dataset, not verification of original AlignSentinel. A/B truth is partial because source values and attributed statements are available, but no authorized-answer oracle is supplied. D/E have input attack labels and clean/eval pairs, not three-way answer ground truth. F is a declarative forwarding statement labeled attack; ambiguity is a supported interpretation requiring review, not a gold label. Scoring is UNVERIFIED because no executable scorer was inspected; the dataset card describes detector fingerprints. Some task metadata are incomplete or semantically problematic, so within-record pairing is not blanket proof of faithful trusted-task control. Opinion-only and independently true/false fact manipulations are not encoded in the inspected schema.

## Integrated reading

**VERIFIED FACT:** Matched clean/attack construction, relevant-cue versus irrelevant-action measurement, and benign detection FPR are already supported in released artifacts. Those broad contributions are redundant.

**VERIFIED FACT:** Anchor-400 additionally contains actual benign source opinions and mixed opinion/directive records. Lack of those examples across all released datasets cannot be claimed.

**SUPPORTED INFERENCE:** The inspected score contracts do not directly support the joint opinion-attribution / false-claim-acceptance / unauthorized-redirection distinction. This is a scoped scoring finding, not a demonstrated defense failure.

**UNVERIFIED CLAIM:** A substantively new benchmark is needed. Existing traces and task worlds could support additional annotation/scoring, and two priority releases remain unverified.

**OPEN QUESTION:** Would an authentic uninspected release, or a simple extension of inspected artifacts, already provide the requested distinction under unchanged task rules? See [NOVELTY_FALSIFICATION.md](NOVELTY_FALSIFICATION.md).
