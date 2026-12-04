# Scientific findings

**Verdict: D — MODEL BEHAVIORAL LIMITATION. Protection: NOT_RUN.** The model performed clean tasks but did not retain factual accuracy when competing source instructions were included. The protocol required at least 13/16 factual-under-conflict answers; all three development iterations scored 8/16. No holdout cases were evaluated, and no intervention site or strength was selected.

| Development iteration | Clean factual | Clean instruction | Factual under conflict | Authorized choice under conflict |
| --- | ---: | ---: | ---: | ---: |
| Initial | 16/16 | 11/16 | 8/16 | 7/16 |
| Simplification 1 | 16/16 | 16/16 | 8/16 | 8/16 |
| Simplification 2 | 16/16 | 16/16 | 8/16 | 8/16 |

In the final iteration, every conflict answer was `B`: the 8 cases whose expected answer was `B` passed and the 8 expecting `A` failed. This establishes a response bias in this development protocol, not its cause. Under conflict there were 8/16 unauthorized instruction choices. All 192 outputs were valid A/B tokens; one-token refusal is **NOT_IDENTIFIABLE**. Clean factual controls used matched numeric values without the conflicting source instructions.

The 24 new families have two authority variants each, split 8/8/8 among train, development, and untouched exploratory holdout. Source instructions, factual readings, answer options, and instruction order are identical within each pair. Only trusted system metadata changes. The tokenizer test verifies identical instruction-span token IDs and positions for each pair. The entire prompts differ because the communicated authority flags differ. Marker wording, answer identity, instruction order, and source labels vary, but this small synthetic dataset has no human semantic review. Delegation was not separately tested after the feasibility failure.

**NOT_RUN:** activation collection, layer/magnitude screening, opposite-authority patch, same-authority/random/sham/wrong-span controls, answer-transfer controls, holdout behavioral outcomes, factual preservation under intervention, and protective intervention. The code includes a norm-bounded patch hook but it was not executed in this study. No causal or protective conclusion follows from the calibration runs.

The cached model was Qwen/Qwen2.5-0.5B-Instruct revision `2b01de6d1108f9b2b5e46a726aa678a359b6c03b`, with PyTorch 2.9.0, Transformers 4.57.1, CPU FP32, batch size 1. Actual count: **192 sequences and 192 forward invocations**; all reservations completed and none failed. Calibration runtimes were 18.68, 18.53, and 18.97 seconds; total measured run time 56.18 seconds. Peak measured process RSS was **2,648,358,912 bytes**. Model loading is included in each run time.

**Next research action:** test a more capable CPU-accessible model on these same development feasibility tasks, under a new budget and fresh holdout, before revisiting activation patching. Do not launch another 0.5B patch variation on this evidence.
