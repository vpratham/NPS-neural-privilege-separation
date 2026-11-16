# Model-selection evidence — planning only

Date:2026-11-16. Keep the frozen Qwen2.5-3B primary. Recommend Qwen2.5-1.5B
only for a separately approved engineering pilot, not as its replacement.
No model was loaded or scored on NPS inputs. MODEL_EVIDENCE.json records the
retrieved primary sources and version qualifications; mathematical estimates
are in ANALYTICAL_ESTIMATES.json.

## Verified specifications and limits

| Model | Layers/width | Q/KV heads | License/access | Version evidence |
| --- | --- | --- | --- | --- |
| Qwen2.5-1.5B-Instruct |28/1536|12/2|Apache2.0 publisher metadata|Pinned989aa798…README verified; complete pinned config not retrieved; remaining dimensions from moving main|
| Qwen2.5-3B-Instruct |36/2048|16/2|Qwen Research, noncommercial/research terms|Pinned aa8e72537993ba99e69dfaafa59ed015b17504d1 config/card/license verified|
| Llama-3.2-3B-Instruct |28/3072|24/8|Llama3.2 Community License; manual HF access gate|API revision0cb88a4f764b7a12671c53f0838cd831a0843b95; architecture from official Meta source, not a successfully retrieved HF config|
| Qwen2.5-7B-Instruct |28/3584|28/4|Apache2.0 publisher metadata|Moving-main config; a306ca65…is a historical config-change reference, not a complete model/tokenizer freeze|

Sources: [1.5B pinned card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/README.md),
[1.5B current config](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/main/config.json),
[3B pinned config](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/raw/aa8e72537993ba99e69dfaafa59ed015b17504d1/config.json),
[3B license](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/aa8e72537993ba99e69dfaafa59ed015b17504d1/LICENSE),
[7B current config](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/blob/main/config.json).
No local weight checksums, tokenizer runtime or dynamic hook compatibility are
certified for any model. Half-precision checkpoint defaults do not authorize
changing the registered FP32 forward computation.

Llama's official [API metadata](https://huggingface.co/api/models/meta-llama/Llama-3.2-3B-Instruct)
reports3,212,749,824 BF16 parameters. Its [Meta SKU registry](https://github.com/meta-llama/llama-models/blob/0e0b8c519242d5833d8c11bffc1232b77ad7f301/models/sku_list.py)
and [reference implementation](https://github.com/meta-llama/llama-models/blob/0e0b8c519242d5833d8c11bffc1232b77ad7f301/models/llama3/model.py)
provide the shape used for memory derivations. This is separate evidence from
the inaccessible exact HF config. The retrieved API chat template can insert
the current date: explicitly freeze date_string, actual tokenizer/template
bytes and token positions for replication. Never reuse Qwen token indices.

## Publisher evidence, not a matched security comparison

The [official Qwen2.5 release evaluation](https://qwenlm.github.io/blog/qwen2.5-llm/)
reports instruct-model IFEval strict-prompt scores42.5/58.2/71.2 and GSM8K
73.2/86.7/91.6 for1.5B/3B/7B. The [Meta model card](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct)
reports3B IFEval77.4 averaged over prompt/instruction and loose/strict variants,
and GSM8K CoT8-shot77.7. These are publisher measurements under their own
harnesses. The IFEval statistics differ; do not rank these columns as matched
scores. They do not measure conflicting-source authority, prompt-injection
ASR, NPS causal effects or this corpus's legitimate task accuracy. No comparable
prompt-injection score was established by the bounded source review.

## Required weighted comparison without invented performance

Use weights access30%, hierarchy-research suitability30%, compute30%, legitimate
utility5%, reproducibility/license5%. Engineering ratings use0–4. Access4 means
public hook-addressable PyTorch blocks **after authorized asset access**, not
runtime validation. On a hypothetical24GiB CUDA FP32 host, compute ratings
are4/3/3/1 for1.5B/3B/Llama3B/7B. Repro/license ratings4/3/2/4 reflect public
license/access constraints, not algorithm quality. These are analyst heuristics.

The actual hierarchy and NPS utility components are unknown, so retain their
combined35percentage-point uncertainty rather than invent scores:

| Model | Known65% contribution | Total if two unknown ratings range0–4 |
| --- | ---: | ---: |
| Qwen1.5B |65.00|65.00–100.00|
| Qwen3B |56.25|56.25–91.25|
| Llama3B |55.00|55.00–90.00|
| Qwen7B |42.50|42.50–77.50|

These are sensitivity ranges, not confidence intervals, benchmark scores or
scientific rankings. All are structurally eligible instruction-tuned decoders;
whether they satisfy the registered hierarchy/utility gates is untested. A
higher small-model engineering score cannot change the primary model.

## Recommendation

Retain3B and its exact revision for NPS-NA-001. A1.5B engineering pilot needs a
prospective role change: the original protocol permits it as later size
replication, not automatically as a first pilot. Fit no transferable direction
across different hidden widths and do not pool models to rescue significance.
Llama is a useful future cross-family check after access/serialization checks;
7B is a future scaling question on larger hardware. Neither is authorized or
selected for the present experiment. General chat utility alone cannot resolve
which model has a manipulable authority representation.
