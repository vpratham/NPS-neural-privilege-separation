# Reproducibility

- Base revision before this change: `3720f2b0b4140a9604e6f1e192496839a2e71306`.
- Python: 3.14.6; package dependencies: standard library only. Focused tests used pytest 9.2.0 in the existing `.venv`.
- Track S: regenerate cases with `python3 experiments/nps_firewall_v01/scenarios/generate_cases.py`; run `python3 -m nps_firewall benchmark --backend scripted` and `--backend adversarial`. Scripted inference uses deterministic fixtures and no network.
- Track R: `python3 experiments/nps_firewall_v01/run_real_benchmark.py`; installed Ollama model `qwen2.5:3b`, ID `357c53fb659c`; 16 call limit per run, CLI default generation settings, no model download. CLI does not report token usage. Local inference had no paid API charges.
- Focused tests: `.venv/bin/python -m pytest tests/test_nps_firewall.py -q`; output in `results/test_results.txt`.
- Repository-wide pytest was attempted and stopped during collection with 45 errors from missing historical-suite dependencies and import path conflicts; output in `results/full_pytest_collection.txt`.
- Historical integrity: `git diff --exit-code HEAD -- experiments/nps_neural_authority neuralFirewallV2 neural_firewall neural_state_firewall docs` returned 0 before commit. No frozen experiment file was staged.
