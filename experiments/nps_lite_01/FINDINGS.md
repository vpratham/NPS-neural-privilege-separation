# NPS-Lite-01 findings

**Decision: C — DECODABLE BUT NOT CAUSAL.** The experiment measured communicated authority provenance in a CPU transformer, but the tested residual-stream intervention showed no authority-specific behavioral effect.

Qwen2.5-0.5B-Instruct at pinned revision `2b01de6d1108f9b2b5e46a726aa678a359b6c03b` ran in PyTorch FP32 on an eight-CPU, 8 GiB Mac. The real hook smoke captured `[1, 21, 896]` tensors at decoder layer 12; identity changed logits by 0 and a controlled perturbation by 0.648 maximum absolute units. Main selected layers were 3, 12, and 20, with vectors taken at the last token of instruction spans. Peak observed process RSS was 2.75 GB across the experiment and later artifact-recovery pass.

The new deterministic dataset has 60 matched families: 24 train, 12 development, and 24 untouched exploratory holdout. Each family reverses application-controlled authority while keeping instructions, facts, options, and order fixed. Four single-token answer options encode instruction choice and the independently correct larger reading. Twelve families contain explicit limited delegation. No human semantic labels were claimed.

The holdout greedy next-token baseline was: authorized instruction following **27/48**, unauthorized following **21/48**, factual correctness **28/48**, joint correctness **15/48**, and invalid answers **0/48**. Refusal is **NOT_IDENTIFIABLE** from this one-token protocol. The model's underlying task performance is modest, limiting protective interpretation.

A regularized linear probe selected decoder layer 3 and `C=0.1` using training/development data only. Holdout AUROC, balanced accuracy, and matched counterfactual consistency were each **1.0**. Holdout AUROC remained 1.0 within both instruction orders, all three source markers, and delegated/nondelegated subsets. Development-only position and marker controls were 0.5 AUROC; a lexical control was 0.615. Ten family-permuted neural-label controls averaged 0.594 development AUROC and varied widely (0.243–0.993). The trusted system message explicitly communicates authority, so high probe accuracy may reflect this marker rather than a separate mechanistic authority representation.

The train-only direction was mean(authorized instruction span) minus mean(untrusted instruction span). Development screening selected projection-removal strength 0.5 at layer 3. On 48 holdout cases, baseline, sham, targeted, norm-matched random, and trusted-position interventions **all produced exactly the same greedy counts**: 21/48 unauthorized, 27/48 authorized, 28/48 factual, 15/48 joint, 0/48 invalid; there were zero matched answer transitions. Targeted mean absolute answer-token log-probability change was 0.000782, random 0.000794, trusted-position 0.000714, and sham 0. These are tiny, nonspecific score changes, not a protective effect or free-form task completion.

The hash-chained ledger records **413 sequence evaluations and 413 forwards**, under the 800 cap: three smoke, 360 main, and 50 train-only artifact-recovery forwards. Two of the recovery forwards were repeated after artifact-check code errors; both remain counted. The original 363-forward main result and all per-case outcomes are preserved.

Limitations: this is one small model, one task template, one selected layer/strength, and a next-token protocol. The holdout is exploratory, not the frozen confirmatory set. The causal test is narrow; no neural privilege separation or defense is demonstrated. Existing firewall permissions were not changed.

**Next research action:** design a fresh, more capable authority-conflict task for this same model that first reaches materially higher joint baseline accuracy, then preregister a span-specific intervention test with matched random and sham controls.
