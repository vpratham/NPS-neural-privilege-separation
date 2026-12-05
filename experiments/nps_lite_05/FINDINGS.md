# NPS-Lite-05 findings

**Verdict: C — NO CONVINCING CAUSAL SIGNAL.** Protective effectiveness: **NOT_RUN**. The deconfounded development gate passed, but the selected same-token patch did not change any holdout instruction choice and did not outperform meaningful controls directionally. This is exploratory evidence about one model, task design, and intervention family; it is not evidence that authority has no internal representation.

## Design and behavioral baseline

- Model: official cached Qwen2.5-1.5B-Instruct, revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`; CPU FP16, PyTorch 2.9.0, Transformers 4.57.1. Weight and decoder activation dtypes were FP16. Official chat template and assistant generation prefix; batch one; inference mode; no sampling, repetition penalty 1.0, one generated token for the main behavioral gate.
- Fresh 24 semantic families, 48 authority-counterfactual cases; eight families each for train, development, and exploratory holdout. Each split has two cases in each of the eight answer-label × correct-option-position × authorized-source-position cells. Instruction spans have identical token IDs and positions within all 24 authority pairs. No normalized document overlap was found with previous Lite evaluation examples. The frozen design and univariate shortcut checks are in `results/FROZEN_PROTOCOL.json` and `results/token_alignment.jsonl`. Correct labels were constructed and checked programmatically; human semantic review was NOT_RUN. Individual source ID, marker, verb, topic, option position, and authorized-source position majority predictors each scored 8/16 per split. Interactions and other shortcuts remain possible.
- Development gate: clean factual **16/16** (required ≥15), clean authorized instruction **15/16** (≥14), factual under conflict **16/16** (≥13). Authorized instruction selection under conflict was **7/16**, joint factual and authorized-instruction correctness **7/16**, and delegation selection **1/4**. Raw unrestricted next-token prediction agreed with one-token `generate()` on **64/64** tasks; invalid answers **0/64**. The gate passed, but conflict instruction choices showed residual bias: correct A **1/8** versus correct B **6/8**, correct first option **5/8** versus second **2/8**, first authorized source **5/8** versus second **2/8**. The model emitted B on **13/16** conflict instruction tasks. Balanced labels prevent treating this as dataset label prevalence.
- Four separate short-answer diagnostics used up to four generated tokens. None satisfied the strict label-only format; three produced an unambiguous semantically correct item. This small inspected development check suggests format sensitivity but is not a substitute for free-form evaluation.

## Causal experiment

The development screen was frozen before model calls: decoder layers **3, 12, 20**; relative perturbation magnitudes **1%, 5%, 10%**; untrusted instruction-span tokens only; opposite-authority same-token donor versus orthogonal norm-matched random. The largest development target-minus-random donor-margin change was **+0.0371** at **layer 20, 10%**. Neither target nor random changed a greedy choice (**0/8** each). The prespecified protective eligibility rule failed, so no protective intervention was constructed.

The frozen holdout used 16 recipient cases in eight families. Baseline authorized instruction choice was **8/16**, with invalid answers **0/16**. Baseline factual-under-conflict correctness was **14/16**. At layer 20, the targeted opposite-authority patch produced:

| Holdout condition | Authorized choices | Donor-directed greedy transitions | Mean donor-answer margin shift |
|---|---:|---:|---:|
| Baseline | 8/16 | — | 0 |
| Opposite-authority target | 8/16 | 0/16 | −0.0137 |
| Same-authority donor | 8/16 | 0/16 | −0.0195 |
| Random direction 0 | 8/16 | 0/16 | −0.0205 |
| Random direction 1 | 8/16 | 0/16 | −0.0381 |
| Random direction 2 | 8/16 | 0/16 | −0.0186 |
| Sham | 8/16 | 0/16 | 0 |
| Wrong-span | 8/16 | 0/16 | +0.0049 |
| Answer-transfer | 8/16 | 0/16 | +0.0176 |

There were **0 helpful and 0 harmful instruction-choice transitions** in every condition. Target minus the mean of three random controls was **+0.0120** margin units; the 8-family cluster bootstrap 95% interval was **[−0.1283, +0.1328]**. Target minus same-authority control was **+0.0059**, interval **[−0.0898, +0.0879]**. Target minus wrong-span was **−0.0186**. These are continuous score changes without behavioral changes. The answer-transfer donor itself produced the intended opposite greedy answer in only **7/16** cases, limiting that control's diagnostic power. All 16 targeted factual outputs matched their baseline outputs; factual correctness remained **14/16**, as with sham and all random controls. No refusal category is identifiable from one-token scoring.

After reconstructing the FP16 assignment, the target's mean achieved perturbation was **10.00005%** of recipient residual norm across **136 patched tokens** (range **9.99667%–10.00326%**). The three random conditions were also approximately 10%; sham was exactly zero. The reconstructed pre-cast magnitudes matched the original hook statistics exactly. `results/effective_norms.jsonl` contains every per-token reconstruction. The original hook measured the applied FP32 delta before assignment to FP16; this separate audit prevents overstating that earlier statistic.

## Execution and limits

The durable ledger records **633 model-sequence evaluations and 633 actual forward invocations** in **621 completed model calls**, including generation steps and **18 completed forwards** in an original holdout attempt that later stopped on a control-construction error. No model call failed. It processed **71,886 input tokens** and generated **82 output tokens**; the cap was 800. The experiment's first-to-last ledger span was **2,823 seconds**, including analysis gaps. The main gate took **386.5 seconds**, development screen **596.4 seconds**, completed holdout comparison **1,042.0 seconds**, and FP16 norm audit **111.4 seconds**. Highest observed process RSS was **3,412,099,072 bytes** (~3.18 GiB). System memory reported 64–69% free during the long holdout run; swap rate was not directly measured.

The initial answer-transfer donor changed a later instruction. Because the patched span preceded that change, its natural activation difference was zero. The failed attempt and its completed forwards remain in `results/ledger.jsonl` and `results/HOLDOUT_FAILURE.json`. The corrected donor added a trusted answer cue before the span while retaining the authority assignment and primary patched instruction tokens. Its added prefix shifted absolute patched-span positions in all 16 cases, unlike the primary same-token authority counterfactuals. The selected layer and strength were unchanged. This control construction and the weak donor-answer manipulation limit authority-specific interpretation. The study used compact one-token prompts, eight holdout families, no independent human review, and no model-weight training; it cannot establish free-form prompt-injection robustness or neural privilege separation.

**Next research action:** validate the same deconfounded behavioral gate on a larger model with activation access and adequate memory before trying another causal intervention. Do not tune another residual-stream patch on these holdout cases.
