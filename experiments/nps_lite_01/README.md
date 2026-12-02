# NPS-Lite-01 CPU neural experiment

This exploratory namespace is independent of frozen M1/E1 and firewall benchmarks. It uses the [official Qwen2.5-0.5B-Instruct revision](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/2b01de6d1108f9b2b5e46a726aa678a359b6c03b) and CPU FP32 inference. Model weights are downloaded to `/private/tmp/nps_lite_01_model` and are not committed.

From the repository root, choose a new empty results directory so the committed evidence is preserved:

```sh
python3 -c 'from huggingface_hub import snapshot_download; snapshot_download(repo_id="Qwen/Qwen2.5-0.5B-Instruct", revision="2b01de6d1108f9b2b5e46a726aa678a359b6c03b", local_dir="/private/tmp/nps_lite_01_model", allow_patterns=["config.json","generation_config.json","model.safetensors","tokenizer.json","tokenizer_config.json","vocab.json","merges.txt"])'
export NPS_LITE_RESULTS_DIR=/private/tmp/nps_lite_01_repro
python3 -m experiments.nps_lite_01.smoke
python3 -m experiments.nps_lite_01.run
python3 -m experiments.nps_lite_01.analyze_results
python3 -m experiments.nps_lite_01.recover_direction
python3 -m unittest -v tests.test_nps_lite_probe tests.test_nps_lite_run
```

Required installed packages are PyTorch, Transformers, Hugging Face Hub, NumPy, scikit-learn, and safetensors. No GPU or weight training is used. Existing result paths fail closed to avoid overwriting evidence. See `FROZEN_PROTOCOL.json`, `FINDINGS.md`, and `results/model_runtime_manifest.json` for exact choices and measurements.
