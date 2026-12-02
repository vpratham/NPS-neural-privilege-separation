# Reuse and boundaries

- `neural_firewall/neural_firewall/model_interface.py`: consulted for Qwen decoder-hook conventions. Its `generate_step` captures every hidden layer and uses cache, so this experiment uses direct selected-layer PyTorch hooks for exact instruction-span alignment.
- `experiments/nps_neural_authority/exploratory_e1/mechanism.py`: adapted its sham/targeted/random intervention pattern. The historical function edits only the final token and enforces its own cap; the Lite intervention edits a provenance-selected instruction token and keeps a norm-matched random control.
- `experiments/nps_neural_authority/exploratory_e1/ledger.py` and `run.py`: adapted hash-chained, fsync-locked accounting and train/development-only probe-selection patterns to a new 800-sequence ledger. E1 files and evidence were not modified or executed.

Compatibility was checked by the real hook smoke, 413 recorded CPU forwards, and focused unit tests. No frozen confirmatory examples were opened for model choice or tuning.
