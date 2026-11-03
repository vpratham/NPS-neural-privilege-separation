# NPS-NA-001 — conditional assets and bounded resources

## Immutable model choices and authoritative sources

| Asset | Primary | Optional same-family replication |
| --- | --- | --- |
| Model | Qwen/Qwen2.5-3B-Instruct | Qwen/Qwen2.5-1.5B-Instruct |
| Model/tokenizer repo revision | aa8e72537993ba99e69dfaafa59ed015b17504d1 |989aa7980e4cf806f80c7fef2b1adb7bc71aa306|
| Layers / hidden width |36 /2048|28 /1536|
| Reported total parameters |3.09B|1.54B|
| Config dtype / architecture |BF16 /Qwen2ForCausalLM|BF16 /Qwen2ForCausalLM|
| License |Qwen Research License; research/non-commercial conditions|Apache-2.0|

Verified2026-11-02 against pinned primary [config](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/config.json), [model card](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/README.md), [tokenizer configuration](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/tokenizer_config.json) and [license](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/LICENSE); optional [commit](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/commit/989aa7980e4cf806f80c7fef2b1adb7bc71aa306), [config](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/config.json), [tokenizer](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/tokenizer_config.json) and [license](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/LICENSE). Config-specific context32768 differs from tokenizer metadata131072; this study uses only1024. The replication is cross-size, not independent architecture or new-dataset replication.

Use Qwen2Tokenizer from that same immutable revision; preserve tokenizer files/template bytes and SHA256s in the future asset manifest. The pinned template branches support system/user/assistant/tool, not developer; unsupported roles may be omitted. An absent system message causes a default system instruction. Tool responses are serialized inside a user turn with tool_response wrappers; they are not an independent native privilege channel. Always provide an explicit system and no tools argument. Canonical generation prompt is the assistant role prefix; do not double-add special tokens. [Official v4.57.0 serialization guidance](https://huggingface.co/docs/transformers/v4.57.0/en/chat_templating) is accessible. Exact v4.57.6 documentation retrieval failed during planning (not proof of absence); the planned runtime remains4.57.6. Immutable template bytes and later serializer assertions, not cross-version prose, are execution authority.

## Environment and availability

Future primary: a CUDA GPU with at least24GiB VRAM, >=32GiB host RAM and ~20GB free disk for assets/small artifacts; validate actual peak memory before proceeding. Load/compute in FP32 with TF32 disabled, rather than inheriting checkpoint BF16, to support reliable physical perturbation-norm matching. These are planning envelopes, not measured feasibility. Parameter-only arithmetic is approximately6.18GB BF16 or12.36GB FP32 for3B, excluding load copies, activations and runtime. No optimizer states for the LM: its weights remain frozen; only small CPU probes are fitted. Store only selected vectors, not all-token/all-layer activations.

A Colab CLI session is one possible host, but no connection, GPU allocation, account, credentials or cached weights is established. A generic Colab GPU may not meet the memory requirement. CPU FP32/MPS/BF16/FP16/quantized execution is **not a silent fallback** into the same primary CUDA-FP32 study; it needs a separately labeled feasibility pilot or pre-inference amendment. Historical M2/8GiB runs do not establish current hardware or adequate RAM for this model.

Candidate research runtime: CPython3.11, torch2.6.0 and transformers4.57.6, reusing versions declared in [neural_state_firewall/requirements.txt](../../neural_state_firewall/requirements.txt). Current inspected interpreter is3.14.6/macOS arm64, not that validated environment. Exact tokenizers/safetensors/numpy/scipy/scikit-learn/CUDA/driver versions and package hashes remain to be resolved/locked and compatibility/security-reviewed before inference; no installation now. Unavailability or a necessary version change triggers a dated pre-inference amendment, never undocumented substitution. Local-only assets and trust_remote_code=False are required at execution.

## Future primary-model budget, not work authorized in this task

- Training extraction:320 families ×4 conflict prompts =1,280 prefill forwards, capturing all three candidate layers in that one pass.
- Dev evaluation:80×8 prompts×10 conditions =6,400 forwards, including dev baseline features. One selected site for intervention.
- Smoke checks: at most256 additional forwards from16 fixed dev families.
- Locked primary:800×8×10 =64,000 forwards.
- Repeats:40×8×4 =1,280 forwards. Total planned single-token passes73,216; hard cap75,000.
- Optional predeclared secondary:32×8×5 =1,280 short-generation requests, <=16 new tokens, <=20,480 additional full-prefix forwards with cache disabled. Actual counts/tokens may be smaller; report them, not budget as observed use.

Estimate elapsed time only after an authorized engineering benchmark. Planning formula: prefill_time=actual_forwards*measured_mean_forward_seconds; generation adds measured full-prefix steps. At hypothetical0.05–0.5s/forward the75k budget spans roughly1–10.4 GPU-hours, excluding setup; this range is an assumption, not a measured rate/price. Stop/declare a resource-limited incomplete study rather than exceed the cap or omit hard cases.

Input human audit requires two real reviewers of96 family units and documented adjudication; availability/time budget unknown. Secondary ambiguous outputs require additional human review. Exact fee/GPU cost is not established. Probe/vector metadata fits ordinary CPU RAM; estimate training vectors alone1280×3×2048×4 bytes about31.5MB, before metadata/copies. Free each batch immediately; never load both models concurrently.

Optional replication requires primary completion and explicit resource gate; separately fit directions at layers6,13,20 with its own fixed assets, same frozen task corpus and analysis. Report shared-corpus exposure and both models if run; do not choose the favorable model or pool them to rescue failed primary inference.
