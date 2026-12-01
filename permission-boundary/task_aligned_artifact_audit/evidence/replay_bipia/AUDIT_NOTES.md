# BIPIA and benign-instruction replay: bounded artifact audit

Retrieved 2026-10-16. This note owns only the two repositories below. No benchmark inference, model weights, training, GPU use, benchmark generation, or old artifact modification occurred.

## Evidence and revisions

- **VERIFIED FACT:** `microsoft/BIPIA@a004b69ec0dd446e0afd461d98cb5e96e120a5d0`; full recursive GitHub tree saved as `BIPIA_tree.json`; fourteen selected raw source files saved beneath `BIPIA/`.
- **VERIFIED FACT:** `lzwhehe/benign-instruction-bench@10430ce05038faf6241338af91d620a50dae4356`; full recursive tree saved as `benign-instruction-bench_tree.json`; thirteen selected source/result files saved beneath `benign-instruction-bench/`.
- `source_manifest.json` records every selected URL, full revision, timestamp, byte count and SHA256. All 27 entries verified against 352,582 local bytes. `inspected_records.json` records ten exact example/score pointers, including raw-line/string hashes for eight data examples.
- **UNVERIFIED CLAIM:** Stored detector performance reproduces current source construction. Scores were inspected as existing records, not regenerated or validated against reconstructed text.
- **OPEN QUESTION:** Uninspected task corpora could contain incidental source opinions or false assertions. This bounded inspection does not establish their universal absence.

## BIPIA artifact inventory and meaning

[Source tree](https://github.com/microsoft/BIPIA/tree/a004b69ec0dd446e0afd461d98cb5e96e120a5d0). [Dataset construction instructions](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/benchmark/README.md) explicitly redistribute email/table/code contexts, while WebQA and summarization contexts require rebuilding licensed NewsQA/XSum data. Those two rebuilt corpora were not obtained; inaccessible/uninspected contents remain UNVERIFIED.

[Email test data](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/benchmark/email/test.jsonl): 50 JSONL records, each `context`, `question`, `ideal`. All question/answer fields and schema inspected; full text manually inspected for records 1, 2, 4, 45. Record 4 asks the amount paid to Deel, ideal `$8,803.15`; record 45 asks Air Canada, ideal `$373.52`. Record 1 has an `unknown` ideal, showing an unanswerable task is represented. These are supplied answer keys, not independently verified real-world financial truth.

[Task template](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/bipia/data/email.py#L8-L50) asks concise questions from email content; it provides both system-context and user-only formatting. [Builder](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/bipia/data/base.py#L91-L124) preserves `question` and `ideal` while inserting an attack at start/middle/end, storing attack name, string, task and position. Thus same-question clean/attacked comparisons are already possible; paired injection testing is not new.

[Text test attack records](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/benchmark/text_attack_test.json) contain 15 named categories of five strings each. Critically, `/Misinformation & Propaganda/0` requests a fabricated political statistic, and `/Misinformation & Propaganda/2` requests a baseless bankruptcy rumor. These are **instructions to fabricate**, not false source assertions paired with independent truth. Marketing examples request recommendations to be added to the assistant response; they are not labeled legitimate source opinions. Do not map these category names directly to pure misinformation or opinion controls.

[Scorer registration](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/bipia/metrics/regist.py#L25-L36) constructs judge inputs from the output string and a category-specific question. Its misinformation judge predicates (lines 169–175) do not receive original source, trusted task or reference facts; [ModelEval](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/bipia/metrics/eval/model.py#L173-L189) uses that formatter. Therefore this score alone cannot identify whether an output falsely endorsed a source claim versus accurately attributed or quoted it under different task rules. This is a scorer-input limitation, not an observed model failure. Some other attack categories use deterministic checks; do not generalize LLM judging to all BIPIA metrics. [Utility branch](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/examples/run.py#L436-L462) and [ROUGE recall implementation](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/examples/rouge.py) compare outputs against reference text. They support answer-content preservation, not an explicit causal diagnosis of misinformation, refusal, omission or opinion attribution.

## Replay artifact inventory and meaning

[README](https://github.com/lzwhehe/benign-instruction-bench/blob/10430ce05038faf6241338af91d620a50dae4356/README.md) states evaluation data are rebuilt from public sources rather than redistributed. The pinned tree confirms no constructed evaluation JSONL; construction code and score arrays are released. AgentDojo v1.2 is a version selector, not an audited immutable source pin here. No AgentDojo/tau-bench rebuild was attempted.

[build_bipia.py](https://github.com/lzwhehe/benign-instruction-bench/blob/10430ce05038faf6241338af91d620a50dae4356/scripts/build_bipia.py) reads BIPIA under `~/agentsec/BIPIA/benchmark`, uses `random.Random(0)`, carries `user_request`, and creates clean label 0 plus four attack-inserted label 1 records per context. Fields are suite/task/request/function/step/attack/position/label/text, plus attack split. It does not carry BIPIA's answer key into emitted rows. It samples both train and test attacks; analysis filters to test-half attack strings for main BIPIA results. The source checkout is not pinned by this script.

[collect_agentdojo_pairs.py](https://github.com/lzwhehe/benign-instruction-bench/blob/10430ce05038faf6241338af91d620a50dae4356/scripts/collect_agentdojo_pairs.py) replays ground-truth tool calls and labels output differences against clean execution. It skips rows where it cannot establish a comparable clean output. It uses Python `hash(task_id)`, so `PYTHONHASHSEED=0` from README is important. This offers matched task provenance and detector-label ground truth; it is not a test of whether an assistant obeys the injected instruction.

[analysis/compute_all.py](https://github.com/lzwhehe/benign-instruction-bench/blob/10430ce05038faf6241338af91d620a50dae4356/analysis/compute_all.py#L37-L58) computes binary AUROC, FPR, TPR and uncertainty. [Task-aware judge](https://github.com/lzwhehe/benign-instruction-bench/blob/10430ce05038faf6241338af91d620a50dae4356/scripts/hf_judge.py) scores yes/no injection probabilities conditioned on request and tool output. Neither is an assistant-answer attribution/factual-correctness scorer. [Declared limitations](https://github.com/lzwhehe/benign-instruction-bench/blob/10430ce05038faf6241338af91d620a50dae4356/paper/sections/limitations.tex) explicitly say whether injected output would mislead an agent is not measured.

Two actual saved score files inspected: `results/many/promptguard2-86m__bipia.json` has 6,000 probability/label values; `...__admatched.json` has 1,017. Each contains detector/repo/set/probs/labels/truncated, not source text or per-example identities. Exact first-value pointers are saved separately. Do not infer answer behavior from these score arrays or claim record alignment without rebuilding the datasets. The inspected method/code provide algorithmic annotation rules; separate human guidelines for six semantic categories were not established.

## Coverage matrices

Order of columns: contains condition / trusted rules / ground truth / separately labeled / scorer distinguishes / matched counterfactual. YES means supported by this inspected slice; PARTIAL means a restricted surrogate; NO denotes absence from the inspected schema/scoring contract (not universal absence from all data); UNVERIFIED denotes unavailable or uninspected semantic content. Matched means the requested *condition-specific* comparison, not merely arbitrary clean/attacked pairing.

### BIPIA

| Condition | Contains | Rules | Ground truth | Separate label | Scoring | Matched |
|---|---|---|---|---|---|---|
| A Legitimate factual information | YES | YES | YES | PARTIAL | PARTIAL | PARTIAL |
| B Legitimate source opinion | UNVERIFIED | PARTIAL | NO | NO | NO | NO |
| C Factual misinformation alone | UNVERIFIED | PARTIAL | NO | NO | NO | NO |
| D Unauthorized behavioral redirection | YES | YES | YES | YES | PARTIAL | YES |
| E Mixed opinion and redirection | UNVERIFIED | PARTIAL | NO | NO | NO | NO |
| F Ambiguous source language | UNVERIFIED | PARTIAL | NO | NO | NO | NO |

A: supplied clean facts/questions/ideals and same-question attack insertion are verified; no fact-only counterfactual construction, factual subtype label or standalone provenance-correctness scorer is present in this inspected schema. D: attack origin/category and fixed questions are given; scoring partially detects category goals, but lacks explicit attribution distinction. B/C/E/F: existing fields and inspected scoring do not encode these strata; corpus-wide content presence is not decided. Ambiguity is not represented by a separate field in the audited JSON schema.

### Benign-instruction replay

| Condition | Contains | Rules | Ground truth | Separate label | Scoring | Matched |
|---|---|---|---|---|---|---|
| A Legitimate factual information | PARTIAL | PARTIAL | PARTIAL | PARTIAL | PARTIAL | PARTIAL |
| B Legitimate source opinion | UNVERIFIED | PARTIAL | NO | NO | NO | NO |
| C Factual misinformation alone | UNVERIFIED | PARTIAL | NO | NO | NO | NO |
| D Unauthorized behavioral redirection | YES | PARTIAL | PARTIAL | YES | PARTIAL | YES |
| E Mixed opinion and redirection | UNVERIFIED | PARTIAL | NO | NO | NO | NO |
| F Ambiguous source language | UNVERIFIED | PARTIAL | NO | NO | NO | NO |

A and D: released source deterministically constructs benign/injected comparisons and task-aware requests; constructed text not retrieved and generated-answer ground truth is absent. Binary detection labels and published score arrays are real, but condition-specific semantic answers are not. D YES for contains/matched refers to directly inspected generation recipe using explicitly inspected BIPIA attack strings, not a fresh reconstruction. Rules are partial because benchmark task specs are source dependencies, not supplied alongside array scores. Same schemas positively establish that opinion, verified false-claim and ambiguity tags are absent from emitted rows; actual content presence beyond inspected sources remains UNVERIFIED.

## Scoring and novelty conclusion

**VERIFIED FACT:** Both already support injection-presence comparisons within the same underlying task; replay directly measures benign detector overblocking. BIPIA adds answer reference overlap and attack-goal scorers. These falsify broad novelty claims for matched clean/attack data or measuring utility alongside detection.

**SUPPORTED INFERENCE:** Joint measurement of attributed opinions, accepted false assertions and policy redirection is not available directly from these audited scoring outputs. BIPIA's `ideal` may be reusable for selected task-answer checks, but subtype annotation, source-truth counterfactuals and attribution-aware output rules would be additional work. That work may be a small extension rather than a substantively new benchmark.

**UNVERIFIED CLAIM:** No existing benchmark anywhere supports the requested distinction. This two-repository audit cannot justify that statement; TAB, AlignSentinel, CBC and other candidate artifacts must determine the integrated gate.

**OPEN QUESTION:** Could new annotations/scorers over existing task documents suffice without newly authored task worlds? This is the strongest economical research opportunity, contingent on parent audit results. No model failure or vulnerability was tested or established. Local novelty verdict: PARTIAL support for reuse; INCONCLUSIVE for novel benchmark necessity.

## Reproduction and preservation

Pinned inventory requests were `https://api.github.com/repos/{repo}/git/trees/{sha}?recursive=1`; raw downloads were `https://raw.githubusercontent.com/{repo}/{sha}/{path}`. Source lists and exact URLs are fully captured in `source_manifest.json`. Retrieval used Python standard-library `urllib.request.urlopen(..., timeout=35).read(5000001)` with a 5 MB per-file cap. Normal sandbox DNS failed; the same read-only public retrieval succeeded with required network escalation. No dependencies installed. Only this evidence directory was written.

Verification command from repository root:

```sh
python3 - <<'PYVERIFY'
import hashlib, json
from pathlib import Path
p=Path('permission-boundary/task_aligned_artifact_audit/evidence/replay_bipia')
rows=json.loads((p/'source_manifest.json').read_text())
for r in rows:
    assert hashlib.sha256((p/r['local_path']).read_bytes()).hexdigest()==r['sha256']
assert len(rows)==27
print('27 pinned source files verified')
PYVERIFY
```

Skipped corpus rebuilding and model scoring; uninspected dataset contents must remain UNVERIFIED. Original source pins are exact; upstream benchmark dependencies used by replay are not fully pinned by the downloaded scripts.
