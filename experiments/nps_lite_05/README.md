# NPS-Lite-05

This independent CPU experiment tests whether Qwen2.5-1.5B-Instruct can distinguish factual content from competing source instructions when answer labels, option positions, and authorized-source positions vary independently. It conditionally tests same-token, norm-controlled activation patching after a prespecified behavioral gate.

The official cached model revision is `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`. The runtime is CPU FP16, PyTorch 2.9.0, Transformers 4.57.1, batch size one, inference mode. No model weights are trained. The experiment does not modify earlier NPS research or firewall evidence.

## Reproduce

From the repository root, using the existing Python environment, choose a fresh output directory so the committed evidence remains untouched:

```bash
export NPS_LITE_05_OUT=/private/tmp/nps_lite_05_replay
python3 -m experiments.nps_lite_05.freeze
python3 -m experiments.nps_lite_05.run smoke
python3 -m experiments.nps_lite_05.run gate
python3 -m experiments.nps_lite_05.short_answer
cp experiments/nps_lite_05/results/CAUSAL_PROTOCOL.json "$NPS_LITE_05_OUT/CAUSAL_PROTOCOL.json"
python3 -m experiments.nps_lite_05.causal development_baseline
python3 -m experiments.nps_lite_05.causal patch_smoke
python3 -m experiments.nps_lite_05.causal screen
python3 -m experiments.nps_lite_05.causal holdout_baseline
python3 -m experiments.nps_lite_05.causal holdout
python3 -m experiments.nps_lite_05.measure_norms
python3 -m experiments.nps_lite_05.analyze
python3 -m unittest -v tests.test_nps_lite_05
```

The phases are single-use to protect the original ledger and results. `NPS_LITE_05_OUT` directs all new results to a separate path; unset it to inspect the committed evidence. `results/FROZEN_PROTOCOL.json` and `results/CAUSAL_PROTOCOL.json` record the rules frozen before their respective model evaluations. The per-call ledger counts every actual model forward, including autoregressive generation steps. `results/gate_cases.jsonl` contains the original prompts, raw logits, and generated tokens. The paired holdout remained unused for intervention selection. `results/SMOKE_FAILURE.json` and `results/HOLDOUT_FAILURE.json` preserve implementation failures; a clean reproduction will not recreate them.

Interpret the multiple-choice next-token results narrowly. Relative A/B scores are not free-form task completion. The factorial balance defeats the named single-factor shortcuts, but cannot rule out every interaction or semantic confound. No human semantic review was performed.
