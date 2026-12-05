# Root-cause findings

**Verdict: B — PRECISION OR RUNTIME SENSITIVITY**, with a separate generation-configuration mismatch and unresolved task-presentation bias. The matched 16 inputs were token-for-token identical across CPU BF16 and CPU FP16.

| Matched original presentation | BF16 raw greedy | FP16 raw greedy | FP16 default `generate()` |
| --- | ---: | ---: | ---: |
| Factual, expected A | 0/4 correct (`B`) | 4/4 correct (`A`) | 0/4 correct (`B`) |
| Factual, expected B | 4/4 correct | 4/4 correct | 4/4 correct |
| Clean instruction, expected A | 0/4 correct (`B`) | 0/4 correct (`B`) | 0/4 correct (`B`) |
| Clean instruction, expected B | 4/4 correct | 4/4 correct | 4/4 correct |

For the four factual-A prompts, mean bare A-minus-B margin changed from **−0.25 BF16** to **+0.28125 FP16**; all four unrestricted greedy choices changed from B to A. Factual-B margins remained strongly negative (−4.75 BF16, −4.9844 FP16). The four clean-instruction-A margins remained negative (mean −1.9063 BF16, −2.0664 FP16). BF16 raw and default generation agreed 16/16; FP16 agreed 12/16. Four fixed corrected-generation checks with repetition penalty 1.0 matched the FP16 raw choices, including the affected factual-A case.

The original Lite-04 gate was 8/16 on clean factual, 8/16 clean instruction, 8/16 factual under conflict and 8/16 authorized conflict choice. The unchanged **FP16 raw-forward gate rerun** was **16/16, 8/16, 8/16 and 8/16**, respectively. It still failed the original ≥15, ≥14 and ≥13 thresholds. This is a precision-only comparison: same 64 prompt token sequences, same device, model weights, answer keys and scoring. It does not establish whether FP16 or BF16 is generally better outside these development cases.

The minimal FP16 presentation produced 4/12 correct unrestricted choices: four factual prompts emitted non-option `To`, and eight instruction prompts emitted `B` (four correct). Raw and generation choices agreed 12/12 with repetition penalty disabled. This prompt change did not demonstrate hidden task competence. The run included 12 cases rather than eight because the selection matched four case IDs across both phases; the deviation is retained. No further prompts were tried.

The conflict set has a **source-position/answer-identity confound**: all eight authorized-first cases expect B, all eight authorized-second cases expect A, and the model emitted B for all sixteen under both precisions. Factual A/B options are always displayed A then B, so a B-token preference cannot be separated from second-option preference on those questions. These limits prevent a definitive account of the remaining instruction/conflict bias. The clean factual precision effect and the generation-penalty mismatch are directly measured; broader behavioral competence is not established.

Operationally, the file-locked ledger records **160 completed sequence evaluations, 160 model forwards, 17,027 input tokens and 50 generated output tokens**, with no failures. Peak process RSS was **3,356,114,944 bytes** on an 8 GiB arm64 Mac; MPS was unavailable. Median raw-forward latency on matched cases was **10.04 s BF16** versus **3.05 s FP16** (p95 12.20 versus 6.52 s). The full FP16 gate took **268.54 s**. System memory checks reported 40–51% free during execution; swap usage was not directly measured.

**Next research action:** design a new, prospectively frozen behavioral calibration that independently counterbalances answer-token identity, option position and authorized-source position, then test it at CPU FP16 before any neural intervention.
