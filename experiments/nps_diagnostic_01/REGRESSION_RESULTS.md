# Verification

- `python3 -m unittest -v tests.test_nps_diagnostic_01`: focused selection, historical confound and generation-penalty evidence tests passed.
- `python3 -m compileall -q experiments/nps_diagnostic_01 tests/test_nps_diagnostic_01.py`: passed.
- Ledger: 160 reserved, 160 completed, 0 failed; two audited one-token generations each invoked exactly one model forward.
- Frozen manifest held identical prompt-token hashes across BF16/FP16; the comparison script checks every matched `input_ids` array.
- No previous Lite, frozen neural, or firewall artifact was edited.
