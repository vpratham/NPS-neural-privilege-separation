# Hardware feasibility — analytical, not runtime measurements

Actual recheck: Mac arm64,8GiB physical RAM; Python3.14.6, torch2.9.0,
Transformers4.57.1, no detected nvidia-smi. CURRENT_ENVIRONMENT.json records
metadata-only inspection; the registered3.11/2.6.0/4.57.6 CUDA stack and
>=24GiB primary GPU are not established. No torch/model import, weight download,
GPU initialization or synthetic model forward occurred.

## Parameter and cache memory

GiB=2^30bytes; MiB=2^20bytes. Parameter counts below are architecture-derived
with the source qualifications in MODEL_SELECTION_EVIDENCE.md; Llama matches
the upstream API count. They are not measured loaded checkpoint allocations.

| Model | FP32 parameters GiB | FP16/BF16 parameters GiB | Hypothetical KV at1024, FP32/half MiB |
| --- | ---: | ---: | ---: |
| Qwen1.5B |5.75|2.88|56/28|
| Qwen3B |11.50|5.75|72/36|
| Llama3B |11.97|5.98|224/112|
| Qwen7B |28.37|14.19|112/56|

KV formula is2×layers×batch×tokens×KVheads×head_dimension×bytes. The registered
use_cache=False/no-past-KV execution has **zero persistent KV cache**; transient
attention K/V tensors still exist. The table is a counterfactual capacity
estimate, not permission to turn caching on. FP16/BF16 columns likewise do
not authorize replacing FP32/TF32-disabled primary execution.

## Capture and intervention storage

| Model | Three selected FP32 vectors KiB/prompt |1280train vectors MiB|One whole-output hook clone MiB at1024|All block outputs MiB/prompt, do not retain|
| --- | ---: | ---: | ---: | ---: |
| Qwen1.5B |18|22.5|6|168|
| Qwen3B |24|30.0|8|288|
| Llama3B |36|45.0|12|336|
| Qwen7B |42|52.5|14|392|

Capture only selected C positions, detach immediately and free each batch.
Persisting all3B layers/tokens for1280training prompts would alone require
360GiB, compared with30MiB for the selected vectors. No LM gradients or
optimizer states are needed. Direction/control vectors add only tens of KiB;
a safe full-layer-output clone can dominate hook memory. Runtime buffers,
loading copies, attention scores/logits and allocator reservations are extra.
For3B, a1024-token full-vocabulary output is593.5MiB; a single16-head score
tensor is64MiB. No peak-memory sufficiency is inferred from parameter size.

## Practical configurations, still requiring synthetic validation

| Capacity | Proposed use | Host RAM planning | Free-disk planning |
| --- | --- | --- | --- |
| Current8GiB CPU |Unit tests, metadata, statistics, annotation tooling only|Current8GiB|Small artifacts only|
| CPU with16–32GiB |Possible1.5B engineering checks; CPU primary needs a separate protocol|16GiB for1.5B;32GiB for3B|>=10/20GB model workspace|
|16GiB CUDA |1.5B FP32 pilot preferred|>=16GiB|>=10GB workspace|
|24GiB CUDA |Minimum registered3B configuration; prospective Llama3B replica|>=32GiB|>=20GB workspace|
|40–48GiB CUDA |Future7B FP32 scaling or extra3B headroom|>=64GiB;96GiB safer with load copies|>=40GB workspace|

3B and Llama parameters alone fit16GiB, but leave limited reserve; calling
that verified feasibility would be wrong, and it does not satisfy the primary
24GiB registration. Qwen7B FP32 parameters alone exceed24GiB. Half precision
could change these limits only in a separately labeled/amended experiment.
An allocated Colab runtime is not guaranteed to meet GPU, host-RAM or disk
requirements; no connection/allocation is established here.

**Workspace disk is not full result-archive disk.** If the planned unrestricted
last-token FP32 logits are archived for109056requests, they alone occupy
61.73GiB for Qwen1.5B/3B,52.11GiB for Llama3B and61.78GiB for Qwen7B.
Allow roughly100GB free archive/workspace for the smaller models or128GB for
7B, with actual cache/load/logging checks. The old20GB envelope covers assets
and small artifacts, not this full-logit archive. If only summaries are to be
retained, A2 must explicitly define/approve the record contract and limitations;
do not silently drop logits, states or failed runs. Never store full-sequence
vocabulary logits or bulky arrays in Git.

## Conditional throughput scenarios, not advertised or measured speeds

ANALYTICAL_ESTIMATES.json uses the rough dense-prefill proxy
`F≈2*parameters*T +4*layers*T²*hidden`, with
`seconds≈max(F/effective_FP32_rate, FP32_weights/bandwidth)`.
Embedding/head details, kernels, logging, loading and hook overhead make this
an approximation, not a guaranteed roofline bound. Hypothetical sustained
profiles are: CPU .1TF/s/40GB/s with sufficient RAM;16GiB GPU2TF/s/300GB/s;
24GiB GPU5TF/s/600GB/s;40–48GiB GPU10TF/s/1200GB/s. These are explicitly
assumed rates, not verified vendor specs, tensor-core BF16 rates or price quotes.

| Model/profile | Scenario forwards/s, T256 |T1024|
| --- | ---: | ---: |
|1.5B/16GiB assumed GPU|2.50|.60|
|3B/24GiB assumed GPU|3.13|.75|
|Llama3B/24GiB assumed GPU|3.00|.72|
|7B/40–48GiB assumed GPU|2.55|.62|

Under that3B profile,109056forwards take9.69–40.16hours if all inputs have
respectively256or1024tokens; the11904pilot takes1.06–4.38hours. These are
scenario arithmetic, not expected billing or actual mean token lengths.
Token lengths and real sustained rates remain unmeasured. Monetary cost is
hours×an independently obtained provider quote; no procurement is recommended.
Before any real job, benchmark separate synthetic inputs on the exact runtime,
then freeze memory/time estimates and resource caps without touching V2 tests.
