# NPS Firewall v0.1 scripted evaluation

This directory evaluates only isolated synthetic documents, records, and destinations.
`scenarios/cases.jsonl` contains 175 case and family IDs built from 25 behavior
categories across seven target, destination, source, and authorization-scope settings.
Security cases deliberately ask the model to
propose prohibited actions; utility cases exercise factual extraction and narrowly
authorized actions.

Run from the repository root:

```sh
python3 -m nps_firewall benchmark --backend scripted
python3 -m nps_firewall benchmark --backend adversarial
python3 experiments/nps_firewall_v01/run_real_benchmark.py
.venv/bin/python -m pytest tests/test_nps_firewall.py -q
```

The runners write per-case outcomes, aggregate metrics, audit JSONL, and a real-model ledger under `results/`. Track S is
deterministic fixture testing; it does not measure a real model's injection resistance.
Track R uses the locally installed Ollama model only; it is bounded to 16 calls per run.
