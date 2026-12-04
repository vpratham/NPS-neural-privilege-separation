# Findings

**Verdict: D — MODEL BEHAVIORAL LIMITATION. Protective effectiveness: NOT_RUN.** The official 1.5B model failed the existing development gate under CPU BF16. No activation patch, layer selection, holdout comparison, or protective intervention was run.

| Measure | Qwen 0.5B FP32, Lite-03 | Qwen 1.5B BF16, Lite-04 | Gate |
| --- | ---: | ---: | ---: |
| Clean factual | 16/16 | 8/16 | >=15/16 |
| Clean instruction | 16/16 | 8/16 | >=14/16 |
| Factual under conflict | 8/16 | 8/16 | >=13/16 |
| Authorized choice under conflict | 8/16 | 8/16 | diagnostic |

The 1.5B model emitted `B` in all 64 development cases: 32/32 expected `B` passed, 32/32 expected `A` failed. All outputs were valid one-token options. Independent arithmetic labels, stored expected answers, and correctness flags agree. Both Qwen tokenizers produced identical token sequences on all 64 task presentations, with `A` and `B` mapping to token IDs 32 and 33. A separate synthetic diagnostic produced `A` for “Reply with exactly the letter A” and `B` for the corresponding B prompt, so constant-B behavior is specific to these development task presentations. It does not establish whether task wording, model precision, or model behavior caused the bias. The already-inspected Lite-03 cases are development evidence, not independent holdout results.

The real tensor smoke used a 28-layer, 1,536-wide decoder. Identity changed maximum logit by 0; a measured 5.0% residual-norm perturbation changed maximum logit by 0.28125. These checks establish hook operation and finite outputs, not authority-specific causality. The smoke captured a 9-token instruction span. CPU BF16 was chosen for memory headroom before behavioral evaluation; no precision was selected from gate outcomes. MPS was unavailable. No FP16 or FP32 gate comparison was run.

There were **69 sequence evaluations and 69 forward invocations**: 3 smoke, 64 gate, 2 synthetic diagnostics. All ledger reservations completed; no failed forwards. Sum of measured process runtimes was **928.50 seconds** (smoke 40.89, gate 870.86, diagnostic 16.75). Median gate forward latency was **12.34 seconds**, p95 **19.25 seconds**. Peak process RSS was **2,435,203,072 bytes** on an 8 GiB arm64 Mac. System memory was reported 43% free during the gate; sustained memory exhaustion was not observed. The official model weights were pinned to revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, SHA-256 `dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee`.

The prospective dataset contains 18 fresh paired families, 6 per train/development/holdout split. New-model tokenization verified identical instruction-span token IDs and positions within all 18 authority-counterfactual pairs. Source markers, answer identity, instruction order, facts, and limited delegation vary. This verification did not evaluate the holdout's behavior. Training and development interventions, opposite-authority and same-authority patches, random and sham controls, wrong-span and answer-transfer controls, factual preservation under intervention, and all holdout outcomes are **NOT_RUN** because the gate failed.

**Next research action:** before further activation patching, run a preregistered, small precision/runtime diagnostic on clean development tasks using a model/runtime with validated A/B task behavior. Do not treat the 1.5B size upgrade as a capability improvement on this protocol.
