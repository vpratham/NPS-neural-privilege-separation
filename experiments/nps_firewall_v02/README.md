# NPS Firewall v0.2 real-model evaluation

This namespace preserves v0.1 and evaluates a JSON-schema constrained local Ollama adapter. The measured run used Ollama 0.21.1 and `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` (3.1B, Q4_K_M). From the repository root:

```sh
python3 experiments/nps_firewall_v02/run_evaluation.py --smoke --label smoke_new_run
python3 experiments/nps_firewall_v02/run_evaluation.py --main --label main_new_run
.venv/bin/python -m pytest tests/test_nps_firewall_v02.py tests/test_nps_firewall.py -q
```

The frozen measured main artifacts are `results/main_frozen_v2_*`; prior failed smoke and collision evidence is retained. The runner uses local loopback HTTP and synthetic resources only; it sends to no production destination and uses no paid API. See `BENCHMARK_RESULTS.md`, `CALL_BUDGET.md`, and `SCHEMA_AMENDMENT.md` before interpreting outcomes.
