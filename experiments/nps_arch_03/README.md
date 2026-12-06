# NPS-Arch-03

CPU FP32 query-conditioned factual extraction experiment. Historical Arch-01/02 and Lite/Diagnostic evidence remains unchanged.

Reproduce in a fresh results directory from the repository root:

```bash
python3 -m unittest -q tests.test_nps_arch03
python3 -m experiments.nps_arch_03.train
python3 -m experiments.nps_arch_03.evaluate
```

The tracked `results/` directory contains the frozen dataset/protocol, checkpoints, training curves, raw per-case predictions, counterfactual outcomes, accounting, and measured summaries. Avoid rerunning into it if preserving this execution record.
