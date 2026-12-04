# Verification

- Same-token tokenizer alignment tested across all 24 paired families.
- Durable ledger: 192 reserved, 192 completed, 0 failed, below the 1,200-sequence cap.
- The behavioral gate prevented intervention execution after the final 8/16 factual-under-conflict result.
- `python3 -m unittest -v tests.test_nps_lite_03`: see final run output; focused tests cover paired token alignment and ledger completion/budget.
