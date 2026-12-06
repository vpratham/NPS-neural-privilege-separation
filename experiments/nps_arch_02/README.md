# NPS-Arch-02

Independent CPU FP32 experiment with a miniature shared-stream baseline, static separated transformer, dynamic privilege-separated transformer, and deterministic grammar reference. The previous Arch-01 and Lite evidence remains untouched.

Reproduce from the repository root with Python 3.14, PyTorch 2.9.0:

```bash
python3 -m unittest -v tests.test_nps_arch02
python3 -m experiments.nps_arch_02.train --smoke
python3 -m experiments.nps_arch_02.train
python3 -m experiments.nps_arch_02.evaluate
python3 -m experiments.nps_arch_02.structural_checks
python3 -m experiments.nps_arch_02.loss_replay
python3 -m experiments.nps_arch_02.ablations
python3 -m experiments.nps_arch_02.corrected
python3 -m experiments.nps_arch_02.corrected_evaluate
```

Run in a fresh copy of `experiments/nps_arch_02/results/` to preserve the measured artifacts. The protocol and dataset manifest are frozen in that directory.
The primary holdout should be evaluated once. The loss replay checks exact checkpoint reproducibility; structural supplement and bridge ablations are separately labeled exploratory.
The `corrected/` results use a separate seed and a protocol frozen before that correction's training and holdout. Its purpose is to test the omitted trusted data-query path without reusing the first holdout.
