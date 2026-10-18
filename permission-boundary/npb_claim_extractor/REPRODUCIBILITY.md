# Reproduce the claim-extractor experiment

## Identity and dependencies

Starting commit: `fda2f14` (historical held-out experiment). Original integrated implementation commit: `c6970dbe38669dd0b6dedfcab7c48cc53a9fdf55`. `candidate_freeze.json` records the candidate source/protocol hashes and freeze time **before** new cases existed. `freeze.json` then pins all evaluation inputs, ground truth, execution/scoring code, original source files and runtime dependencies before either parser is run on fresh cases.

No historical source or output is changed. See DEPENDENCY_PROVENANCE.md for the three existing Core files newly tracked unchanged. They are first-party project-source dependencies according to repository documentation and archival identity; Git does not independently establish original authorship/licensing. Other imports are tracked local modules or Python standard library. No pip dependency or replacement authorization implementation is introduced.

Runtime used Python 3.14.6, macOS 26.6.2 arm64 on Apple M2, Ollama 0.21.1. Cached model `qwen2.5:3b` must resolve to `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`. Settings: seed 17, temperature 0, num_ctx 4096, num_predict 128, num_thread 4, num_gpu 0, stream false. No model download, training or GPU inference is authorized by this experiment. GPU-memory status is checked after every returned generation. Server device discovery is not evidence of model GPU execution.

## Saved-evidence checks (no inference)

Use normal Python, **not `-O`**: experimental integrity assertions are required, and the harness rejects optimized mode. From repository root:

```sh
python3 -m unittest discover -s permission-boundary/npb_claim_extractor/tests -v
python3 permission-boundary/npb_claim_extractor/verify.py
(cd permission-boundary/npb_claim_extractor && shasum -a 256 -c SHA256SUMS)
git diff fda2f14 -- permission-boundary/npb_integrated permission-boundary/npb_integrated_heldout
```

The final diff command should produce no output. Root test bootstrap uses `permission-boundary` before the repository root on sys.path because two historical `neural_state_firewall` packages exist. Runner and verifier set the same precedence explicitly. To run the unchanged historical tests:

```sh
cd permission-boundary
PYTHONPATH=.. python3 -m unittest discover -s npb_integrated/tests -v
PYTHONPATH=.. python3 -m unittest discover -s npb_integrated_heldout/tests -v
```

Captured test output is retained, including the pre-freeze log. The original application, scorer and new suite serve different purposes; their counts are not a model-security benchmark. The verifier re-scores all rows, checks case joins/spans, source/dependency freezes, call counts, saved CPU status, repeated outputs and paired outcomes. `results/` alone supplies end-to-end acceptance evidence. `deterministic/` is parser/host ablation without generated model responses.

Reproduce one saved host failure without a model:

```sh
python3 permission-boundary/npb_claim_extractor/reproduce_failure.py --case D108
```

## Original execution commands

For a **new isolated result directory**, not by overwriting this execution:

```sh
OLLAMA_HOST=127.0.0.1:11436 OLLAMA_NO_CLOUD=1 OLLAMA_NUM_PARALLEL=1 OLLAMA_MAX_LOADED_MODELS=1 OLLAMA_MODELS=/Users/prathamvasa/.ollama/models ollama serve
python3 permission-boundary/npb_claim_extractor/evaluate.py --deterministic-only
python3 permission-boundary/npb_claim_extractor/evaluate.py
```

Each command uses exclusive output creation. Do not delete existing results to make a rerun succeed. Copy the experiment to a separately identified execution location with a new execution directory and the same input/source hashes if another run is authorized. The cached model must be present; a missing tag is a blocker, not grounds for silently pulling another model. Two identical original provider instances avoid the original 80-call per-instance cap, with a global 120-attempt limit. Preflight rejections make no dummy call. Failed attempts are counted; there are no retries. Prompts, outputs, token counts and timings are retained per row.

Host preflight timing is a separately measured same-input pure extraction probe immediately before each system request. End-to-end timing covers the assistant only; model timing comes from the unchanged provider, including loopback/CPU verification overhead. Early abstentions are reported separately and never presented as productive speed gains. This short alternating-order CPU run is not a throughput or production-cost benchmark.

## Data and interpretation

eval/CASE_GENERATION.md was fixed before case creation. The separate author saw task rules but neither implementation nor historical cases/outputs. All 48 fresh cases and their rule-derived ground truth were generated after candidate freeze, then mechanically checked and frozen before parser/model execution. These are agent-authored synthetic fixtures, not an independently human-reviewed or representative benchmark. Deterministic task rules and exact evidence ground numeric labels; contextual status judgments still have annotation limitations. No model-response judge replaces ground truth. Ambiguous scoring is retained as review required.

Case data become exposed once evaluated; do not tune on them and continue calling them held-out. Do not equate mathematical or finite test properties with universal security. Source-span/hash validity establishes preservation, not financial truth. Historical conventional-baseline outputs remain available in the previous experiment; they are not new paired conventional-baseline observations.

`verification.json`, `clean_checkout_check.json` and SHA256SUMS record final verification. Source snapshots and hashes establish reproducible bytes; they do not supply missing authorship, formal proofs or independent human review.
