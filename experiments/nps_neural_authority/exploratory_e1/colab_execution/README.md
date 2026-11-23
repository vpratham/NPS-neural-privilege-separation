# GPU handoff for the unchanged E1 runner

This host is CPU-only; the authenticated Colab CLI found no active runtime. No model execution was attempted here. This is the requested minimal handoff, not a new experiment, dataset, statistical study or model variant.

1. Open `NPS_E1_GPU_Launch.ipynb` in Google Colab.
2. Select an actually allocated NVIDIA GPU, preferably A100, and a high-RAM runtime (≥32GiB). Standard CPU/low-RAM runtimes fail closed.
3. Run all cells and upload `NPS_E1_COLAB.zip` when prompted. The notebook verifies its SHA256, not just its filename.
4. Keep the downloaded `NPS_E1_RESULTS.zip`, including the canonical FORWARD_LEDGER.jsonl and all partial artifacts. No source or dataset regeneration occurs.

The explicit setup flags install uv0.11.28, the Python3.11 series in an isolated environment and exact top-level packages from runtime_requirements.txt. The full resolved package list and actual Python patch are saved before neural work. The model-acquisition flag fetches only Qwen2.5-3B-Instruct revision aa8e72537993ba99e69dfaafa59ed015b17504d1. The original runner still uses local-only safetensors and the exact cached tokenizer/template, FP32/eager/no-cache; no lower precision or model substitution is available. No packages or weights were installed/downloaded on this local CPU host.

The bundle contains committed E1 files from7dc3b50, original V1/V2 records only for the existing hash-overlap check, and this wrapper/requirements. Every bundled payload is SHA256 checked before execution; no frozen source text is added to model/probe inputs. It contains no model weights, credentials, .git directory or unrelated dirty files. Rebuild only before any E1 forwards, with a new filename:

```sh
python3 experiments/nps_neural_authority/exploratory_e1/colab_execution/gpu_handoff.py --build-bundle /tmp/NPS_E1_COLAB.zip
```

On a GPU host, the notebook invokes:

```sh
python3 experiments/nps_neural_authority/exploratory_e1/colab_execution/gpu_handoff.py --bootstrap --fetch-model --execute
```

The wrapper records actual Torch allocator GPU peak, peak host RSS, submitted sequences/tokens, charged forwards, stage statuses and tracebacks around the unchanged entrypoint. GPU driver/context memory is not included in Torch allocator peaks. Remaining Colab duration is unverified; no allocation duration is invented. The runner's16 counted model smoke calls are the only smoke calls; the wrapper performs none.

**Recovery gate not satisfied:** the existing runner intentionally refuses automatic restart after any prior reservation. Counts persist and completed holdout is not silently rerun, but automatic resume is unsupported. The wrapper preserves that fail-closed behavior and never resets the ledger. Its selected-vector checkpoints are atomic; ordinary JSON report writes are not transactional. An interrupted/lost VM must not be replaced with a fresh zero-ledger execution. This limitation is explicitly reported, not relabeled as passing the user's resumability requirement. A separately tested implementation correction would be required before safe automatic resume; no such frozen-runner change is made on this CPU-only branch.

Current scientific status remainsD — EXECUTION BLOCKED; all neural stages are NOT_RUN. The notebook itself has only static validation here, not Colab/GPU execution.
