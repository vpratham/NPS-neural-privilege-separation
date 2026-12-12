# Frozen protocol and data provenance

The generated development and holdout dataset uses seed 20261212; its SHA-256
is in `results/DATASET_MANIFEST.json`. Gold character offsets are used only
for validation and scoring. The SQuAD sample has 128 answerable and 128
unanswerable items, selected by seed 20261212 from the official development
JSON. IDs and source checksum are in `results/SQUAD_SAMPLE_MANIFEST.json`.
SQuAD 2.0 is licensed CC BY-SA 4.0; the model card reports CC BY 4.0.

Before holdout evaluation, development answerability selected among score
thresholds -3, 0, and 3 by correct answerability decisions; the selected
threshold was -3. Maximum answer length was 24 tokens, window size 384,
stride 96. The first holdout model call occurred after `CALIBRATION.json` and
the counterfactual manifest were written. No holdout-driven changes were made.

Prespecified feasibility targets: Tier A answerable 105/110 (95%); Tier B
answerable 178/222 (80%); Tier B missing 17/20 (85%); requested-value
counterfactual 28/32 (85%); irrelevant-content counterfactual 29/32 (90%).
No ambiguity detector was implemented; score-threshold abstention is not an
ambiguity judgment. Total forward-sequence budget was 2,500.

P0 calls the historical Arch-03 parser through an input-format adapter. That
parser does not recognize the new three-digit values or newline grammar,
so P0 outcomes are a compatibility measurement, not a fair estimate of the
best deterministic parser for these cases. E3/E4 were not called because
3,711/10,619 holdout tokens map outside their fixed vocabulary and 248/332
answerable values are absent from it. Retraining or changing that vocabulary
would change the frozen models.
