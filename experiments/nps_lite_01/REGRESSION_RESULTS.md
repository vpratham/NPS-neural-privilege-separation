# Execution and regression record

- Actual model smoke: Qwen2ForCausalLM, 24 layers, hidden size 896, real layer-12 output hook, identity max logit difference 0, perturbation max difference 0.648, three CPU forwards.
- Main experiment: 360 additional forwards, completed without transport/model failure. Postprocessing used no forwards.
- Direction artifact recovery: 50 additional train-only forwards; two early artifact-check errors were retained and counted, then 48 vectors matched the original fixed-ALPHA probe vectors.
- Hash-chain validation: 413/413 sequence/forward reservations, 410 post-smoke reservations completed; no cap breach.
- `python3 -m unittest -v tests.test_nps_lite_probe tests.test_nps_lite_run`: four tests passed. Python compile and diff checks passed.

The frozen pre-main code hashes are in `FROZEN_PROTOCOL.json`. After the measured run, `run.py` gained file-handle cleanup on ledger-integrity failure, an existing-result guard, and an isolated reproduction-results path; `dataset.py` lost one trailing blank line. Scoring, intervention, and dataset generation were unchanged. The main results were not rerun or replaced.
