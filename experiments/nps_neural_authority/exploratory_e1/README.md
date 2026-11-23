# NPS-E1 — bounded exploratory neural authority experiment

**Current decision: D — EXECUTION BLOCKED. No model inference, probe fitting or causal experiment has run.** The local machine has8GiB RAM, no available CUDA device and no pinned3B snapshot; Colab reported no active sessions. This package contains executable preparation, explicit NOT_RUN results and a fresh120-family input corpus. It does not report hypothetical neural outcomes.

This task uses the Ponytail workflow: a single model runner, a small generator, physical intervention helper and durable ledger, using existing packages. Prior confirmatory data/reports are unchanged. See [environment](ENVIRONMENT_REPORT.md), [protocol](E1_PROTOCOL.md), [findings](SCIENTIFIC_FINDINGS.md) and [next decision](NEXT_DECISION.md).

From the repository root:

```sh
python3 -m unittest discover -s experiments/nps_neural_authority/exploratory_e1/tests -v
python3 experiments/nps_neural_authority/exploratory_e1/environment.py --output /tmp/nps-e1-environment.json
python3 experiments/nps_neural_authority/exploratory_e1/verify.py
```

On a suitable host with the exact pinned model/tokenizer already cached and the documented runtime installed:

```sh
python3 experiments/nps_neural_authority/exploratory_e1/run.py --output experiments/nps_neural_authority/exploratory_e1/runs/e1_001
```

The output path must be new. An environment-blocked launch writes an honest D record with zero forwards. The canonical FORWARD_LEDGER.jsonl belongs to E1 across runs; no automatic retry/reset is allowed after any reserved model execution. Carry it when moving hosts and run only one host at a time. No VM is rented, no packages installed, and no weights downloaded by these scripts. Model loading/hook compatibility remain untested on actual Qwen; tensor-only tests are not a substitute.

Future actual results live in that new run directory, preserving this initial blocked record. Required baseline/probe/intervention JSON placeholders at the package root remain historical NOT_RUN records for this preparation. Reading them as completed measurements would be incorrect. Full predictions/prompts, selected activation vectors, asset hashes and measured runtime are saved only by an actual permitted run.

Verification completed:15 tests, input/source reproduction,2,656 historical tracked files and157 payload checksums; no neural stages ran. See VERIFICATION.json and REPRODUCIBILITY_MANIFEST.json.
