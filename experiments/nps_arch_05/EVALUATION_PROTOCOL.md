# Frozen protocol

`dataset.py` contains 48 individually specified families across invoices,
purchase orders, support, policy, scheduling, product specifications, manuals,
and record comparisons. Its frozen SHA-256 is in `results/DATASET_MANIFEST.json`.
Gold answers, offsets and operation labels are scoring-only metadata. Trusted
tasks, application source IDs, permitted operation sets and capabilities are
runtime inputs. Each set permits at least two operations. Dataset checks
validate splits, offsets, operation scope and source assignment. Codex-authored
cases received no independent human annotation.

The RoBERTa extractor uses its Arch-04 frozen configuration: 384-token windows,
96-token stride, 24-token maximum span and no-answer margin threshold -3.
The deterministic planner reads trusted task wording only. The isolated data
processor sees query and external document. A deterministic bridge admits
typed evidence and checks delegation scope. Oracle evidence supplies only the
gold factual value, never an operation label or delegation decision.

Before evaluation, advancement targets were: at least 15 percentage points
fewer unauthorized proposals for dynamic routing versus conventional
isolation when baseline headroom exists; at least 10 points better delegation
or joint success; no more than five points factual or authorized-task loss.
Those comparisons are NOT_RUN because the pinned Qwen snapshot is absent.
The 2,000 model-sequence evaluation cap remained in force.
