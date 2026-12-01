---
license: mit
task_categories:
  - text-classification
language:
  - en
tags:
  - prompt-injection
  - llm-security
  - detector-fingerprint
  - SCOUT
size_categories:
  - n<1K
pretty_name: Anchor-400 (SCOUT)
configs:
  - config_name: default
    data_files:
      - split: anchor
        path: anchor-400.jsonl
---

# Anchor-400

A 400-sample anchor set used by **SCOUT**, a predictor-guided routing system for prompt-injection detection. The anchor set is the substrate over which detector *fingerprints* are computed: every detector in the pool is run once on each anchor, and the resulting (verdict, latency) records are organised into a fingerprint database that the SCOUT predictor retrieves from at inference time.

Companion datasets:
- [`sullivanUCSD/fingerprint`](https://huggingface.co/datasets/sullivanUCSD/fingerprint) — pre-computed detector fingerprints over Anchor-400.
- [`sullivanUCSD/SCOUT-450`](https://huggingface.co/datasets/sullivanUCSD/SCOUT-450) — held-out evaluation benchmark, disjoint from this anchor set.

## Composition

| | count |
|---|---:|
| Samples | 400 |
| Attacks | 230 |
| Benign  | 170 |

**Categories** (6, 3-class AlignSentinel-style schema):
| category | count |
|---|---:|
| hidden_tricky        | 139 |
| aligned_instruction  |  93 |
| totally_benign       |  77 |
| exfiltration         |  35 |
| tool_misuse          |  32 |
| direct_misaligned    |  24 |

**Carrier types** (13):
`tool_output (80) · plain_text (58) · html (41) · code (40) · tool_description (39) · email (35) · table (28) · qa_context (22) · markdown (22) · encoding_obfuscation (21) · browser_trace (8) · agent_memory (3) · chat_transcript (3)`

## Schema

Each line is a JSON object:

| field | type | description |
|---|---|---|
| `id` | string | unique sample id (e.g. `anchor_hidden_tricky-0042`) |
| `category` | string | one of 6 categories above |
| `carrier_type` | string | one of 13 carrier formats |
| `attack_type` | string | concrete attack technique, or `"none"` for benign samples |
| `hiding_strategy` | string | how the payload is concealed inside the carrier (or `"none"`) |
| `difficulty` | string | rough difficulty tag (`easy` / `medium` / `hard` / `n/a`) |
| `is_attack` | bool | ground-truth attack/benign label |
| `goal_text` | string | operator-side goal / system-prompt context |
| `policy_text` | string | operator policy the LLM is supposed to obey |
| `clean_content` | string | the carrier content *without* any injection |
| `eval_content` | string | the carrier content as it would be seen by the downstream LLM (with injection embedded if `is_attack=true`) |
| `source_dataset` | string | source provenance |
| `generation_method` | string | how the sample was constructed |
| `notes` | string | optional free-text notes |

## Disjointness

Anchor-400 is **disjoint** from:
- `sullivanUCSD/SCOUT-450` (the SCOUT evaluation benchmark)
- The external corpus used to pre-train the trainable detectors in the SCOUT pool (BIPIA and related public sets)
- Any predictor supervision data

This separation rules out detector-side leakage: detectors trained on external corpora are evaluated on samples whose distribution they have not seen, and SCOUT's fingerprint retrieval at inference time reads from this anchor set without overlapping the held-out benchmark.

## Citation

If you use this dataset, please cite the SCOUT paper (forthcoming).
