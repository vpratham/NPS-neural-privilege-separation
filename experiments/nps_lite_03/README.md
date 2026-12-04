# NPS-Lite-03

Fresh same-token authority counterfactuals for Qwen2.5-0.5B-Instruct on CPU. The development behavioral gate failed after two permitted simplifications, so the causal intervention study was stopped. This is an executed negative feasibility result, not a patching result. Previous experiments were left unchanged.

From the repository root, with the Lite-01 model cache available:

```bash
python3 -m unittest -v tests.test_nps_lite_03
python3 -m experiments.nps_lite_03.run calibrate
python3 -m experiments.nps_lite_03.run calibrate --iteration 1
python3 -m experiments.nps_lite_03.run calibrate --iteration 2
```

For reproduction, use a fresh copy of `results/` or a separate checkout; commands refuse to overwrite existing calibration artifacts, and every real forward consumes the durable budget. The 1,200-sequence cap is enforced in `run.py`. `FROZEN_PROTOCOL.json` records the final design and the stop decision. Per-case outputs and all 192 reservations/completions are in `results/`.
