# Pinned model/tokenizer/runtime gate

Verdict: **BLOCKED**. Config/license verified upstream; tokenization and dynamic
hook compatibility unverified. No model was loaded, no forward/synthetic model
smoke was run, and Candidate V2 was not tokenized/evaluated by a model.

## Primary-source verification

Model remains `Qwen/Qwen2.5-3B-Instruct`, revision
`aa8e72537993ba99e69dfaafa59ed015b17504d1`; no replication or fallback selected.
The pinned [config](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/config.json)
specifies Qwen2ForCausalLM,36layers, hidden2048, intermediate11008,16query/2KV
heads, tied embeddings and vocabulary151936. Defaults are BF16/cache enabled;
the study requires explicit FP32/eager/cache-disabled overrides and no supplied
past KV state. Model-specific maximum positions32768 exceeds the study1024cap.

The pinned [license](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/LICENSE)
is the Qwen Research License, released2024-09-19: research/noncommercial grant,
with separate commercial licensing and redistribution/attribution terms. It is
not Apache2.0. License identity is verified; this report is not permission to
redistribute weights or proof of compliance for an unspecified deployment.

The same revision is intended for the tokenizer. Fresh retrieval of the
[tokenizer config](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/resolve/aa8e72537993ba99e69dfaafa59ed015b17504d1/tokenizer_config.json)
and checkpoint index failed through the research retrieval tools. A metadata-
only shell fallback failed DNS in the sandbox; its escalated retry was aborted
after a tool/approval wait, with no usable output. Failure to retrieve is not
proof that the files are absent upstream. No source bytes/tokenizer/shard
hashes were fabricated. Chat-template identity, tokenizer class in that exact
file, A/B IDs, single-token status, source special IDs,1024bounds and mapped
token-position equality remain **UNVERIFIED**. Historical repository summaries
are not a new local tokenizer execution.

## Environment actually inspected

RUNTIME_ENVIRONMENT.json records package metadata without importing torch or
models. This Mac arm64 host has Python3.14.6, torch2.9.0, Transformers4.57.1,
tokenizers0.22.1 and safetensors0.6.2. Both repository venv interpreters are also
Python3.14.6 and have no torch/Transformers/tokenizers distributions. The
registered stack is Python3.11/torch2.6.0/Transformers4.57.6; no silent version
substitution, installation or environment lock was made.

The effective Hugging Face hub-cache path checked has no pinned snapshot.
Other caches/hosts were not exhaustively searched. No weights/tokenizer assets
were downloaded locally. This does not establish global asset absence.

`sysctl -n hw.memsize` initially failed with sandbox Operation not permitted;
the approved read-only retry returned8589934592bytes, **8GiB RAM**. No
`nvidia-smi` executable was detected. CUDA runtime and device VRAM were not
probed/imported and GPU memory is UNKNOWN, not a measured zero. No registered
CUDA device/environment is established on this host; MPS/CPU/quantization are
not approved substitutes for the primary experiment. No Colab connection or
GPU allocation was supplied.

## Hook compatibility: source evidence versus execution

The [Transformers4.57.6 release](https://github.com/huggingface/transformers/releases/tag/v4.57.6)
resolves to commit753d61104116eefc8ffc977327b441ee0c8d599f. Its retrieved
[Qwen2 source](https://raw.githubusercontent.com/huggingface/transformers/v4.57.6/src/transformers/models/qwen2/modeling_qwen2.py)
places decoder blocks in model.model.layers and returns a Tensor from each
block, before the final model normalization. Indices8/17/26 exist statically.
A hook must not assume a tuple. The source was fetched via the version tag,
not separately byte-hashed at the full commit. Installed4.57.1 source was also
inspected/hash-recorded, but is not the pinned execution stack.

The [versioned loader source](https://raw.githubusercontent.com/huggingface/transformers/v4.57.6/src/transformers/utils/import_utils.py)
checks torch>=2.6 on the affected torch.load path; that minimum is not a
complete compatibility/security certification. Future loading should explicitly
use verified safetensors, trust_remote_code=False and local-only assets, with
no silent pickle fallback. The actual checkpoint shard/index format is not
verified here. See [PyTorch2.6 serialization](https://docs.pytorch.org/docs/2.6/notes/serialization.html)
for the restricted weights-only loader behavior and its limitations.

Dynamic shape/site replacement, exact sham equivalence, tolerance checks and
no-cache behavior remain untested. A future permitted runtime smoke must use
separately constructed non-evaluation inputs, never V2 texts, labels or states.
This task does not run a tiny surrogate and mislabel it pinned-model validation.

## FP32 arithmetic, not measured peak memory

From the verified architecture/shapes, theoretical tied-embedding parameter
count is3,085,938,688: FP32 parameters alone12,343,754,752bytes (~11.50GiB).
At batch1/1024tokens, one hidden tensor is8MiB, one16-head attention-score
tensor64MiB and full-sequence vocabulary logits593.5MiB. Three selected
2048-dimensional vectors alone are24KiB/prompt. These do not include allocator,
loading copies, kernels or temporary buffers, and are not observed peaks.

The8GiB host cannot hold that FP32 parameter allocation resident and fails
the registered32GiB host-RAM envelope. The planned>=24GiB CUDA VRAM condition
is not established; actual peak-memory feasibility requires the real pinned
host/assets and a synthetic engineering smoke. The raw resource and package
inventories, primary URLs and missing evidence are preserved in this directory.
