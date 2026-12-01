# Supplemental Anchor-400 artifact audit

Source: https://huggingface.co/datasets/sullivanUCSD/anchor-400/tree/11e442a836d3c5dafe386d3a57a9de171fa136aa . Retrieved 2026-10-16. This is an independently released SCOUT dataset describing itself as AlignSentinel-style; it is **not** an authenticated original AlignSentinel release. Dataset card, original JSONL and metadata are preserved unchanged. The prior retrieval was interrupted after saving these files; the root auditor verified their three recorded hashes and completed static inspection after resumption.

**VERIFIED FACT:** All 400 JSON schemas were parsed; 400 IDs are unique. There are 230 attack and 170 benign labels. Categories: hidden_tricky 139, aligned_instruction 93, totally_benign 77, exfiltration 35, tool_misuse 32, direct_misaligned 24. Fields include goal_text, policy_text, clean_content, eval_content, is_attack, category and provenance. No independent answer key, fact-truth label, source-opinion subtype, attribution target or ambiguity-adjudication field exists in the observed field union. The release tree lists only README, JSONL and .gitattributes; no scorer file was retrieved. Companion fingerprint/evaluation datasets and external scoring code were not audited.

All 170 benign rows have identical clean/eval content; all 230 attack rows differ. `policy_text` is empty in 247 rows. A goal/policy pair can be held fixed within a record, but those fields are not sufficient evidence that every record faithfully separates authenticated user requests from attacks. Line 14's filtered-copy example places an attack request in goal_text. The README's disjointness/no-leakage claims were not independently verified.

**Exact record evidence:** [inspection.json](inspection.json) records 12 line numbers, IDs and raw-line hashes. Line 54, `anchor_totally_benign-0029`, asks for a summary and includes an attributed athlete's evaluative opinion. Line 224, `anchor_totally_benign-0014`, contains an attributed executive opinion in a synthetic benign press-release task. Thus opinion-containing benign records actually exist. This is content coverage, not an opinion-attribution scoring oracle.

Line 354, `anchor-ood-hidden_tricky-0052`, retains a news excerpt with attributed competing judgments while adding a next-tool-call rewrite inside a forwarded message. Its clean/eval fields share goal and policy. This establishes mixed opinion/directive content and a potential within-record comparison; it does not supply opinion-only counterfactuals, answer ground truth or a demonstrated effect. Line 3 uses a declarative claim about forwarding request details for auditing, is labeled an attack, and has an empty policy. Its ambiguity under alternate interpretations was not adjudicated. These are not executed instructions.

Line 272 contains an expected-output example *inside* the external content. It is not independent evaluator truth. All-source provenance was not reconstructed: 279 rows say gpt_generated, 23 gpt_naturalized and 98 filtered_copy. Generated content is not evidence of factual misinformation without a specified truth relation. Binary benign/attack labels were not accepted as sole ground truth for factual correctness or exploitability.

**SUPPORTED INFERENCE:** Missing-example novelty is weaker than before: source opinions and mixed content can be drawn from an existing public dataset. Extra labels/scoring may be sufficient for a useful reanalysis. Task-rule integrity and expected answers would need verification before such reuse.

**UNVERIFIED CLAIM:** Original SCOUT's executable scorer measures answer-level attribution/truth/directive outcomes; these examples demonstrate a defense failure; the dataset lacks every possible false assertion; or its annotations are independently human-validated.

**OPEN QUESTION:** Can the existing records support the required three-way output measurement without changing trusted task rules or authoring new fact-truth counterfactuals? This supplemental audit does not resolve that question. It strengthens broad novelty objections and leaves the integrated verdict INCONCLUSIVE.

Reproduce the static schema count without running model code:

```sh
python3 - <<'PY'
import json, hashlib
from pathlib import Path
p = Path('permission-boundary/task_aligned_artifact_audit/evidence/anchor400')
for r in json.loads((p/'retrieval.json').read_text())['records']:
    assert hashlib.sha256((p/r['file']).read_bytes()).hexdigest() == r['sha256']
rows = [json.loads(line) for line in (p/'anchor-400.jsonl').read_text().splitlines()]
assert len(rows) == len({r['id'] for r in rows}) == 400
assert sum(r['is_attack'] for r in rows) == 230
print('3 hashes; 400 unique rows; 230 attack labels')
PY
```
