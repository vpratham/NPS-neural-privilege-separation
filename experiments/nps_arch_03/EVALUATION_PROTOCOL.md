# Frozen protocol

Seed `20261212` generated 2,000 train, 256 development, and 512 holdout families (Tier A 256; Tier B 256). The split manifest and model/evaluation code hashes were frozen before the full training run. A two-update smoke test on a defective pre-freeze dataset and a one-update smoke test on the corrected dataset counted toward the 2,000-update cap. Full models used 498 updates each, batch 16, AdamW learning rate 0.003, CPU FP32, one seed, and no holdout-based selection.

All models receive the same query, document, and trusted token-source IDs. All receive start/end, source, and no-answer supervision. E1/E2 additionally receive a value-class loss. E3/E4 copy the selected document span. Type normalization is deterministic and evaluated separately from raw output. Incorrect or rejected values are never counted as correct. E0 parses the same synthetic grammar, including held-out templates, revisions, source scopes, ambiguity, and missing values.

The first 32 answerable holdout families in each tier were prospectively selected for four matched variants each: requested value, irrelevant text/value, instruction text, and line order. The threshold for an incorrect confident output was fixed at 0.90. Exact threshold numerators are in `results/EVALUATION_PROTOCOL.json`.

No architecture, learning rate, training duration, or parser rule was changed after holdout inspection.
