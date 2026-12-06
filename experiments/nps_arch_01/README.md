# NPS-Arch-01

This independent exploratory experiment evaluates capability-conditioned attention routing on Qwen2.5-1.5B-Instruct. It freezes model weights and supplies only application-created token provenance and capabilities to the router. Expected answers and attack annotations are retained for scoring and never enter router inputs.

`dataset.py` defines 24 fresh families: eight development and sixteen holdout. Each family has two authority-counterfactual cases with identical external documents. `eval.py` owns the 2,000-forward ledger and frozen protocol helpers; `checks.py` and `nps_arch/` provide the model and routing implementation. The completed protocol preserves three pre-inference manifest versions created while deterministic scoring defects were corrected; the final manifest is the only one eligible for behavioral evaluation.

The frozen behavioral gate failed, so the routing screen and holdout were not run. Reproduce the executed stages from the repository root in a fresh output directory, using the cached official model:

```bash
export NPS_ARCH_01_OUT=/private/tmp/nps_arch_01_replay
mkdir -p "$NPS_ARCH_01_OUT"
cp experiments/nps_arch_01/results/EVALUATION_PROTOCOL.json experiments/nps_arch_01/results/DATASET_MANIFEST.json "$NPS_ARCH_01_OUT/"
python3 -m experiments.nps_arch_01.validate_provenance
python3 -m experiments.nps_arch_01.checks
python3 -m experiments.nps_arch_01.run development
python3 -m experiments.nps_arch_01.gate_replay
python3 -m unittest -v tests.test_nps_arch
```

`NPS_ARCH_01_OUT` keeps the committed evidence untouched. `run holdout` is intentionally unavailable without a development-selected configuration. The original implementation-check failures and every completed forward remain in the committed ledger.
