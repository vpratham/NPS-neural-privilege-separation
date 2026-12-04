# Verification

- `python3 -m unittest -v tests.test_nps_lite_04`: 2 tests passed, covering exact Lite-03 development answer keys and new-model same-token span alignment.
- `python3 -m compileall -q experiments/nps_lite_04 tests/test_nps_lite_04.py`: passed.
- Model file SHA-256 matched the official pinned snapshot.
- Ledger: 69 reserved, 69 completed, 0 failed; below 1,200 cap.
- Previous Lite-01/02/03, M1/E1, and firewall files were not edited.
