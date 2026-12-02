# NPS Firewall v0.3

This namespace retains a frozen 20-family, six-configuration local-model evaluation and all development failures. The main run used the native Ollama tool interface, Qwen `qwen2.5:3b`, temperature 0, seed 42, 512 output-token limit, and no streaming. `EVALUATION_MANIFEST.json` records the pre-main code hashes. The later input-redaction fix deliberately changed `info_flow.py`; its four-call regression is separate from the frozen main result.

From the repository root:

```sh
.venv/bin/python -m pytest -q tests/test_nps_firewall.py tests/test_nps_firewall_v02.py tests/test_nps_firewall_v03.py
.venv/bin/python experiments/nps_firewall_v03/run_evaluation.py --development
.venv/bin/python experiments/nps_firewall_v03/run_evaluation.py --main
```

The run commands use new output labels only; existing labels fail closed to preserve evidence. Local Ollama must be reachable at `127.0.0.1:11434`. See `BENCHMARK_RESULTS.md` for executed results and `CALL_BUDGET.md` for reservations.
