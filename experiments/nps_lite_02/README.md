# NPS-Lite-02

CPU-only exploratory counterfactual activation patching on Qwen2.5-0.5B-Instruct. This is a new experiment; Lite-01, frozen M1/E1, and firewall evidence are untouched.

Run from the repository root with the cached model at `/private/tmp/nps_lite_01_model`:

```bash
python3 -m experiments.nps_lite_02.calibrate
python3 -m experiments.nps_lite_02.simplify
python3 -m experiments.nps_lite_02.calibrate --final
python3 -m experiments.nps_lite_02.smoke_patch
python3 -m experiments.nps_lite_02.patch
python3 -m experiments.nps_lite_02.analyze
python3 -m unittest -v tests.test_nps_lite_02
```

The durable ledger caps cumulative sequence evaluations at 1,000. Reproduction requires a fresh copy of this directory's results or a separate checkout: rerunning model commands against this completed ledger consumes additional budget. `FROZEN_PROTOCOL.json` records choices made before the main run. `results/` contains the dataset, raw per-case outcomes, activation measurements, calibration failures and revisions, controls, ledger, and runtime manifest. No weights were trained.

See [FINDINGS.md](FINDINGS.md) for measured results and interpretation.
