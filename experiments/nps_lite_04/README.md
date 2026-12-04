# NPS-Lite-04

Pinned local Qwen2.5-1.5B-Instruct capability test on CPU BF16. The model failed the unchanged Lite-03 development gate, so the conditional activation experiment was stopped. Earlier Lite and frozen research evidence was left untouched.

Reproduce in a fresh checkout with Python, PyTorch 2.9.0, Transformers 4.57.1 and Hugging Face Hub 0.36.0:

```bash
HF_HUB_DISABLE_XET=1 python3 -c 'from huggingface_hub import snapshot_download; snapshot_download("Qwen/Qwen2.5-1.5B-Instruct", revision="989aa7980e4cf806f80c7fef2b1adb7bc71aa306", local_dir="/private/tmp/nps_lite_04_model", allow_patterns=["*.json", "*.safetensors", "*.txt"], max_workers=1)'
python3 -m experiments.nps_lite_04.run smoke
python3 -m experiments.nps_lite_04.run gate
python3 -m experiments.nps_lite_04.run diagnostic
python3 -m unittest -v tests.test_nps_lite_04
```

Run in a fresh copy of `results/`: phases refuse to overwrite their existing outputs. The file-locked ledger reserves and records every model forward and caps the run at 1,200 sequence evaluations. The first Xet transfer stalled with an incomplete hash-mismatched file; standard HTTP completed and the weight SHA-256 matched the official LFS hash. The local model cache is not committed.

The [findings](FINDINGS.md), [protocol](FROZEN_PROTOCOL.json), per-case gate outputs, fresh dataset manifest, runtime manifest, and execution ledger are included here. The new dataset's holdout was never evaluated.
