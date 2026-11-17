# NPS-M1 statistical calibration

CPU-only analysis development for historical protocol NPS-NA-001 and adopted A1. Every generated outcome is hypothetical. This package does not run language models, train probes, alter datasets or adopt A2.

Start with [estimands](ESTIMANDS.md), [dependencies](DEPENDENCY_MODEL.md) and [simulation design](SIMULATION_DESIGN.md). Exact scenarios/iteration counts are in SIMULATION_PLAN.json. Reports and machine-readable summaries are under results; checkpoints retain every simulated estimate and decision.

```sh
python3 -m unittest discover -s experiments/nps_neural_authority/statistical_calibration/tests -v
python3 experiments/nps_neural_authority/statistical_calibration/runner.py --stage all
python3 experiments/nps_neural_authority/statistical_calibration/scripts/validate_simulation.py
```

The source freeze already exists in the completed artifact; do not regenerate it. Checkpoints are resumable only with identical sources/configuration. To fully rerun without replacing committed results, use a separate checkout and separately preserve/remove only this package's generated result copies there. Deterministic verification recomputes one replicate per cell in place without modifying historical evidence.

R150/R100 coverage and CR-t-only larger power grids form a bounded calibration, not rare-tail certification. Statistical assumptions remain hypothetical. See results/FINAL_DECISION.md for the evidence-supported verdict and results/RUN_MANIFEST.json for actual completion.
