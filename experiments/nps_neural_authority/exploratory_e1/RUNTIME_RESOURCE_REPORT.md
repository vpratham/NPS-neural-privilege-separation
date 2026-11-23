# Runtime resources — NOT_RUN

|Item|Evidence/status|
|---|---|
|Allocated NVIDIA GPU / VRAM|None available to this execution; VRAM not measured|
|Host|Current macOS arm64; last verified8GiB RAM, not remeasured|
|Local PyTorch/Transformers|2.9.0 /4.57.1, not the pinned GPU stack|
|Target|Qwen2.5-3B-Instruct aa8e72537993ba99e69dfaafa59ed015b17504d1; FP32/eager/no-cache|
|Available Colab duration|UNVERIFIED; no active allocation exists|
|Model peak GPU memory / model peak host memory|NOT_MEASURED; no model loaded|
|Logical model forwards / processed model tokens|0 /0|
|Prepared data|120families/720inputs unchanged; no scenarios regenerated|
|Actual neural stages|All NOT_RUN|

The transfer wrapper measures Torch allocator allocated/reserved peaks and process peak RSS around the actual original runner on a compatible GPU host. These future measurements are not estimates reported as observations. Allocator peaks exclude CUDA driver/context memory. The wrapper introduces no extra model smoke passes; all16 planned smoke passes remain inside the original ledger. Exact installed packages, tokenizer/template/assets and actual stage counts are captured by the real execution if reached. This wrapper itself has no GPU validation here.
