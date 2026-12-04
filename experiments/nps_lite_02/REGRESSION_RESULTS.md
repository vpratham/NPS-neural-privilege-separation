# Verification

- `python3 -m unittest -v tests.test_nps_lite_02`: 2 tests passed. These cover matched authority pairs, tokenizer span alignment, scoring, and ledger budget enforcement.
- Real tensor smoke: identity max logit difference 0; controlled patch max logit difference 0.136692.
- Frozen dataset SHA-256 `228691eaba1da6d8de69984d809538cc73cdbdb1b64de8006d87a9856996a75a`; frozen code hashes recorded in `FROZEN_PROTOCOL.json`.
- Ledger: 584 reserved and 584 completed, no failed or uncompleted reservations.
