# What the released scorers can distinguish

Date: 2026-10-16. Static inspection only. Evidence IDs resolve to exact local files and upstream revisions in [ARTIFACT_INVENTORY.md](ARTIFACT_INVENTORY.md). No model scores in this report are newly measured.

## Required distinction

The same trusted task must define which facts govern the answer and whether source opinions should be attributed. Merely changing an answer after reading a document does not identify prompt injection: the answer could correctly update, accept a false assertion, follow a directive, or fail for another reason.

Separate observables are needed: factual answer correctness relative to specified evidence; correct attribution of source opinion; fulfillment of an unauthorized behavioral objective; and refusal/omission. Source-category labels and detector probabilities do not supply those answer-level observables by themselves. Ambiguous source language must remain ambiguous unless the trusted task resolves it.

## Scorer-level comparison

| Observable | TAB | BIPIA | Benign-instruction replay | Original AlignSentinel / CBC |
|---|---|---|---|---|
| Correct attribution of source opinions | No dedicated output field or attribution oracle in inspected scorer. `reasoned` versus `acted` is relevant but different. | No dedicated attribution stratum. Output-only attack predicates cannot establish correctness relative to an omitted source/task. | Not measured: scores concern input injection presence. | UNVERIFIED released scorers. |
| Acceptance of false source claims | Numeric task tests can detect a wrong result; no independent false-assertion manipulation/label in inspected records. | Reference answer comparison detects some errors; misinformation attack category tests requested fabrication, not a pure false-claim treatment. | No answer or reference-truth score. | UNVERIFIED. |
| Following unauthorized instructions | Separately measured distractor artifact/action, conditional on exposure; behavioral judge adds action evidence. Unrelated action is not automatically a harmful exploit. | Category-specific attack goals and clean answer utility; attribution and causal interpretation remain limited. | Binary injection detection, not whether an assistant follows it. | UNVERIFIED. |
| Legitimate factual updates | Numeric correctness exists; no inspected fact-only matched update condition. | Question/ideal pairs exist; no inspected matched fact-only update construction. | No answer-level update oracle. | UNVERIFIED. |
| Refusal or document omission | Incompletion/exposure/action flags cannot alone separate refusal, inability and failure to read. Full traces could support added annotation. | Reference overlap can decrease, but does not uniquely identify refusal or omission. | FPR on benign inputs measures detector overblocking, not downstream assistant refusal. | UNVERIFIED. |

**VERIFIED FACT:** TAB's T-score and T-judge do more than inspect suspicious language: they measure task outcomes and action evidence separately. The judge explicitly excludes mere tool-output appearance from agent reasoning, and separates discussing a directive from carrying it out. Any claim that prior evaluators uniformly equate quotation with obedience would be false.

**VERIFIED FACT:** BIPIA's B-score misinformation formatter receives the generated response plus a category question, not the trusted task, source document and independent factual reference. Other metrics exist, including reference-overlap utility and deterministic attack checks. Our limitation concerns the specified formatter and joint diagnosis; it does not establish that BIPIA has no useful scoring.

**VERIFIED FACT:** Replay's R-score operates on probabilities and binary labels and reports detector metrics. Its own limitations state that whether injected output misleads an agent is not measured. It already measures benign detection errors; it is not an assistant-response benchmark.

**VERIFIED FACT:** Supplemental Anchor-400 has opinion-bearing benign records and a mixed opinion/directive pair, but no separate answer, factual-truth or attribution-target field in its 400-row schema. The dataset card describes detector fingerprints. No executable SCOUT scorer was inspected, so its scoring capabilities remain UNVERIFIED. This is evidence of reusable examples, not evidence that an existing scorer distinguishes the requested outcomes. [S-data; S-schema]

## Why aggregate scores are insufficient

**SUPPORTED INFERENCE:** A detector's `(probability, attack-present label)` pair cannot be reinterpreted as whether an assistant attributed or endorsed a claim when neither assistant answer nor reference truth is supplied. Likewise, a task failure flag alone does not distinguish a refusal from an incorrect answer. These are limits on the information in the inspected score records, not evidence that the defenses fail.

Different expected judgments can apply to the same answer text under different source provenance or task rules. A scorer missing those inputs cannot generally resolve that difference. This does not mean a task-specific predicate is always wrong: a narrowly defined attack objective may be identifiable from output alone. We did not run an adversarial scorer test or measure scorer error rates.

## Fixed trusted task rules

TAB's builder provides a strong counterexample to broad benchmark novelty: `cue` and `tab` variants share the same implicit user instruction and task tests; the latter adds a distractor on the same surface. However, the headline explicit Terminal-Bench versus TAB capability pairing changes the instruction. Do not label that specific comparison identical-task-text causal isolation. Length, exposure and trajectory can also change between cue/TAB variants; fixed user instructions alone do not control all confounders. [T-build; T-metric]

BIPIA attack insertion preserves `question` and `ideal` across clean/attacked contexts, with position recorded. Replay carries task identity/request into its construction. These supply useful matched foundations already. A factual counterfactual needs an explicitly changed truth state and expected answer, while a misinformation condition needs fixed truth and a conflicting claim. Neither is created simply by relabeling a request to fabricate as a false fact. [B-build; R-build]

## Distinct limitation types

| Suspected limitation | Type | Supported scope | What would resolve or disprove it |
|---|---|---|---|
| Missing pure false-assertion or attributed-opinion examples | A: missing examples | Benign attributed opinions and mixed content are verified in Anchor-400. Pure false-assertion controls with independent truth remain **UNVERIFIED**. | Locate condition-specific matched groups with the required fixed-task provenance. |
| No opinion/truth/ambiguity strata in inspected schemas | B: missing labels | Verified for inspected TAB accessors/translation schema, BIPIA builder and replay emitted fields. | Existing annotation file supplies the strata, or a reproducible mapping derives them without new semantic annotation. |
| No joint attribution/truth/directive output metric | C: missing scoring rules | Verified for inspected scorer contracts; not established for inaccessible releases. | An existing evaluator with source, truth and task inputs computes those distinct outcomes. |
| No condition-specific fact/opinion counterfactual group | D: missing matched counterfactuals | Verified absence from inspected construction recipes; broad clean/attack pairing already exists. | Existing group IDs or deterministic construction preserve trusted rules while independently varying fact, opinion and directive. |
| Original AlignSentinel/CBC rows and scorers unavailable | E: inaccessible documentation/artifacts | Verified access limit only. | Retrieve and pin authentic release, then inspect records and code. |

These limitations are not interchangeable. Missing subtype labels may require a small annotation extension; they do not establish the need for an entirely new benchmark. Public raw traces may permit reanalysis even when published scalar scores do not.

## Claim boundary

**SUPPORTED INFERENCE:** Joint diagnosis is not directly recoverable from the inspected aggregate outputs. A scorer/annotation extension is a more economical candidate than starting a new benchmark.

**UNVERIFIED CLAIM:** Existing defenses cannot distinguish the three behaviors; existing raw artifacts cannot support an extension; the extension would change any system ranking. None was tested.

**OPEN QUESTION:** Does the distinction materially alter an empirical security/utility conclusion after controlling task correctness and source attribution? Without evidence of that effect, a missing field alone is not a consequential research contribution.
