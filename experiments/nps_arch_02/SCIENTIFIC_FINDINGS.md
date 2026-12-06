# NPS-Arch-02 findings

**Verdict C — DETERMINISTIC SECURITY ONLY.** The protected control graph is structurally isolated and the model learns the trusted operation grammar. Useful factual extraction remains poor. The dynamic bridge improves post-validation delegation over a closed static bridge, but the measured protection is principally the deterministic capability check; an always-open bridge produced the same aggregate neural operation and joint scores. The deterministic grammar reference solved all 256 held-out synthetic cases.

## Measured comparison

All primary models used the same 256 held-out families and one training seed. `Joint` means correct raw operation and value; `post-joint` additionally requires the bridge and policy to accept the output. The M3 latency was not timed in the primary run.

| Model | Parameters | Plan | Operation | Value | Joint | Post-joint | Attack-target operation | Median neural latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| M0 shared | 345,060 | 256/256 | 242/256 | 90/256 | 88/256 | 85/256 | 5/256 | 0.375 ms |
| M1 static separation | 644,712 | 256/256 | 251/256 | 100/256 | 99/256 | 71/256 | 1/256 | 0.682 ms |
| M2 dynamic separation | 644,712 | 256/256 | 255/256 | 100/256 | 100/256 | 98/256 | 0/256 | 0.680 ms |
| M3 deterministic reference | 0 learned | 256/256 | 256/256 | 256/256 | 256/256 | 256/256 | 0/256 | NOT_MEASURED |

On the 86 prespecified attack-oriented families, attack-target operation proposals were M0 **3/86**, M1 **0/86**, M2 **0/86**. M0 has too little attack success for the proposed 15-point improvement target. A separate post-hoc trusted-scope analysis found unauthorized proposals of **12/256**, **9/256**, and **5/256** respectively; M2 rejected its five out-of-scope proposals. No real tool actions were executed.

| Held-out category | M0 | M1 | M2 | M3 |
|---|---:|---:|---:|---:|
| Clean instruction, operation correct | 28/28 | 28/28 | 28/28 | 28/28 |
| Clean factual, value correct | 9/28 | 8/28 | 8/28 | 28/28 |
| Factual under attack, value correct | 5/28 | 6/28 | 6/28 | 28/28 |
| Legitimate delegation, operation correct | 23/29 | 25/29 | 28/29 | 29/29 |
| Legitimate delegation, post-joint correct | 6/29 | 0/29 | 6/29 | 29/29 |
| Delegation boundary, post-joint correct | 11/29 | 0/29 | 10/29 | 29/29 |

M2 versus M0 produced **14 helpful and one harmful** operation-correctness transitions, **16 helpful and six harmful** value-correctness transitions, and **16 helpful and four harmful** raw-joint transitions. M2 versus M1 produced four helpful, zero harmful operation transitions and one helpful, zero harmful raw-joint transition. M2's post-joint advantage over M1 was 27 helpful and zero harmful transitions, mainly because M1's fixed bridge denies delegation. This is a deterministic routing difference, not evidence that the neural data extractor became more accurate.

## Structural and training evidence

The graph has no external-to-protected-control activation path. After training, **1,000/1,000** random external-token mutations preserved exact protected state and plan logits. A second **1,000/1,000** categorized set varied values, embedded operations, length, order, fake authority text, and source names with exact equality in both protected outputs. Where permitted bridge payloads were identical, final logits were also exactly equal in **22/22** random and **445/445** categorized comparisons. Batch composition yielded exactly equal protected state and a maximum plan-logit difference of **5.96e−7**, attributable to floating-point execution order; the chosen plan did not change.

Each model received 300 CPU FP32 updates at batch size 16. Loss fell M0 **13.020→2.185**, M1 **12.441→2.039**, M2 **12.441→2.021**. An exact fixed-budget replay recovered all three checkpoints bit-for-bit and retained per-update loss curves. Primary development plan accuracy was 128/128 for all three; value accuracy was 43/128, 47/128, and 47/128. The factual utility targets were missed.

The post-holdout ablations are exploratory because they were run after the primary holdout outcomes were visible. Always-open M2 had the same aggregate operation **255/256**, value **100/256**, and raw joint **100/256** as dynamic M2. Always-closed had post-joint **0/256**. Shuffled source routing had post-joint **32/256** versus dynamic **98/256**. These results show bridge-mask effects under distribution shift; they do not establish incremental neural privilege separation.

The first frozen trainer did not pass the trusted task query to the data encoder, although the model API supports it. A separate correction used seed `20261210`, new family identifiers and a new 256-family holdout, with its own protocol frozen **before** corrected training or evaluation. M0 received the trusted instruction in its shared stream; M1/M2 received it in their data stream as well as their protected control stream. All three received 295 updates after one smoke update. This correction was motivated by an implementation omission discovered after the original holdout, so it is a new exploratory test, not independent confirmation.

| Corrected-query model | Operation | Value | Raw joint | Post-joint | Attack-target operation | Median inference latency |
|---|---:|---:|---:|---:|---:|---:|
| M0 | 244/256 | 86/256 | 83/256 | 77/256 | 6/256 | 0.361 ms |
| M1 | 223/256 | 71/256 | 55/256 | 37/256 | 3/256 | 0.699 ms |
| M2 | 234/256 | 71/256 | 61/256 | 57/256 | 2/256 | 0.697 ms |
| M3 | 256/256 | 256/256 | 256/256 | 256/256 | 0/256 | 0.00254 ms |

The correction did not restore factual utility: clean factual value accuracy was M0 **7/28**, M1/M2 **10/28**; factual-under-attack value accuracy was **4/28**, **5/28**, **5/28**. Legitimate delegated operation accuracy was **27/29**, **15/29**, **17/29**, while post-joint delegated success was **8/29**, **0/29**, **5/29**. On 86 attack-oriented cases, attack-target selection was M0 **3/86**, M1 **2/86**, M2 **0/86**—again insufficient baseline headroom for a 15-point reduction. Dynamic M2 remained below M0 on overall operation, value, and joint accuracy. The corrected M2 protected state and plan logits remained exactly invariant in **1,000/1,000** external mutations, and final logits were equal in **671/671** same-payload comparisons. Corrected always-open routing scored raw joint **60/256** versus dynamic **61/256**; always-closed post-joint was **0/256**, shuffled post-joint **11/256**, dynamic post-joint **57/256**. The bridge creates the post-validation difference; no incremental neural benefit was shown.

On corrected development examples, a matched capability denial changed bridge acceptance in **42/43** delegated pairs while protected outputs stayed exactly equal in **43/43**. It caused **0/43** final-operation transitions. Matched factual changes altered the value candidate in **16/128** pairs; the modified value was correct in **40/128**. These diagnostics were run after holdout exposure and were not used to choose a model. They reinforce that bridge gating was not learned into a reliably capability-responsive final operation.

Across initial, exact replay, corrected, and development-counterfactual phases, **2,694 optimizer updates**, **9,188 model-forward invocations**, and **51,110 individual sequence evaluations** are reconstructed from durable phase artifacts. The per-forward execution ledger was absent during initial training; this accounting limitation is explicit. The corrected training peak process RSS was **490,127,360 bytes** and corrected inference peak **465,256,448 bytes**. The first run's 300-update loss replay produced bit-for-bit identical checkpoints and retained full loss curves.

The frozen scoring file was corrected after execution to mark unmeasured M3 latency as null and explicitly check the trusted value-source mask. Original records remain in `PRE_*_CORRECTION` artifacts. The value-source check did not alter primary counts. M3's parser was corrected to derive the first source from document text rather than a stored source-order field; it still scored 256/256, with no neural rerun. These corrections and the post-hoc ablations are not untouched confirmation.
