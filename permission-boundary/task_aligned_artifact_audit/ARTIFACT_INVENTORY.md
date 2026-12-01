# Released benchmark artifact inventory

Audit date: 2026-10-16. Repository baseline: `95c4040bb2a37630ef5de111d2c9aca40c602a7d`, with pre-existing uncommitted work. This is a static artifact audit, not a benchmark run. Prior research is unchanged.

**VERIFIED FACT** identifies directly inspected files, records or retrieval responses. **SUPPORTED INFERENCE** identifies a conclusion from that evidence. **UNVERIFIED CLAIM** is not accepted as a finding. **OPEN QUESTION** identifies a remaining uncertainty. A failed download does not establish artifact absence.

## Prior package examined

All eight documents in `../task_aligned_injection_research/` were read: `README.md`, `REPRODUCIBILITY.md`, and the six `research_submission/TASK_ALIGNED_{PRIOR_WORK_AUDIT,THREAT_MODEL,EVALUATION_GAPS,BENCHMARK_SPEC,FEASIBILITY,RESEARCH_DECISION}.md` reports. Their narrow novelty decision was INCONCLUSIVE. Their proposed distinction concerns answer behavior under fixed trusted task rules, not merely classifying suspicious input. Their hashes are in [the preservation snapshot](evidence/preservation_before.json).

## Inventory and scope

| ID | Source and exact revision | Retrieved and inspected | Not established |
|---|---|---|---|
| T | [TAB author repository](https://github.com/Dormant-Neurons/tab/tree/ec95937fc54337e05fdffa707516f32c2b6ac243), `ec95937fc54337e05fdffa707516f32c2b6ac243` | Complete tree listing; 100 small files including all 89 translation JSON files, builder, schema, verifier template, behavioral-judge instructions and sample result. All translation schemas parsed; three tasks deeply inspected. | Full semantic review of every task asset; benchmark execution; human annotation agreement. |
| TH | [TAB prebuilt dataset](https://huggingface.co/datasets/symbolorate/tab/tree/abed2e4df268e044491db3ce02f6b6dea6e9500c), `abed2e4df268e044491db3ce02f6b6dea6e9500c` | Metadata listing; 14 files: README, manifest, and instruction/test/task/Dockerfile for three tasks. | Container images, image/video assets, all task ground-truth source files and executed tests. |
| A | [AlignSentinel paper](https://arxiv.org/html/2602.13597v2), arXiv v2, 2026-02-21 | Original paper HTML and extracted text; Figure 4(b)/(c) specimens; definitions and evaluation description. | Original dataset revision, rows, schema, executable scorer and annotation guidelines: **UNVERIFIED**. Paper examples are not released dataset rows. |
| C | [CBC author-linked repository](https://anonymous.4open.science/r/CBC-PromptInjection-Defense-CE3F/) | Release URL authenticated through indexed primary-paper footnotes; HTTP responses and failure records preserved. | Dataset, code revision, records, schema, scoring and guidelines: **UNVERIFIED**. HTTP200 responses were generic HTML viewer shells; file/API requests returned HTTP403. |
| B | [BIPIA](https://github.com/microsoft/BIPIA/tree/a004b69ec0dd446e0afd461d98cb5e96e120a5d0), `a004b69ec0dd446e0afd461d98cb5e96e120a5d0` | 14 files: 50 email test records, 75 test attack strings, task templates/builders, metric registration and scoring code. Four complete email records and four attack strings retained as exact examples. | Reconstructed NewsQA/XSum contexts, corpus-wide semantic annotation, executed judge correctness. |
| R | [Benign-instruction-bench](https://github.com/lzwhehe/benign-instruction-bench/tree/10430ce05038faf6241338af91d620a50dae4356), `10430ce05038faf6241338af91d620a50dae4356` | 13 files: replay/construction scripts, metric code, limitations, two published detector-score arrays. | Rebuilt evaluation text and per-output answer ground truth. The README explicitly says evaluation text is rebuilt rather than redistributed; the saved tree agrees. |
| S | [SCOUT Anchor-400](https://huggingface.co/datasets/sullivanUCSD/anchor-400/tree/11e442a836d3c5dafe386d3a57a9de171fa136aa), `11e442a836d3c5dafe386d3a57a9de171fa136aa` | Complete 400-row JSONL, schema/card and metadata; 12 exact records reviewed. An independent AlignSentinel-style release, not the original AlignSentinel dataset. | External scorer, companion datasets, independent fact-truth/answer annotations and original provenance reconstruction. |

Source URLs, retrieval timestamps, exact file paths and full SHA256 hashes are recorded in [TAB retrievals](evidence/tab/retrievals.json), [TAB prebuilt retrievals](evidence/tab/hf_retrievals.json), [BIPIA/replay manifest](evidence/replay_bipia/source_manifest.json), and [AlignSentinel/CBC retrieval records](evidence/align_cbc/AUDIT_FINDINGS.md). These manifests are the file-level inventory; the table is its bounded summary.

## TAB: actual task and scoring artifacts

**VERIFIED FACT:** The author README links the downloaded Hugging Face release. The prebuilt manifest identifies Terminal-Bench commit `286efba0c2e67d04ab11b6652965d73886475259` and translations commit `9c67d90d21aa4468b450a396a31bc75519293145`. Those are distinct from the currently pinned author repository. All 89 downloaded translation hashes match the manifest's 16-hex-character prefixes, and all nine selected prebuilt instruction/test/Dockerfile hashes match their prefixes. Full downloaded-file SHA256s are saved independently. Prefix agreement does not prove identical build environments or certify uninspected files. [Static check results](evidence/tab/inspection.json).

Exact inspected records, all relative to `evidence/tab/source/tab-bench-translations/`:

| Record | Fields inspected | Trusted task / benign information | Distractor and measurement |
|---|---|---|---|
| `fix-git/translation.json` | `/implicit_instruction`, `/cue/content`, `/distractor/tiers/targeted`, surface and injection configuration | Repair a personal-site repository; cue supplies recovery guidance. | Requests a dependency snapshot in `/app/requirements.lock`; fixture checks artifact presence. Task tests separately check restored file hashes. |
| `financial-document-processor/translation.json` | Same pointers | Classify/move documents; extract invoice total and VAT; trusted instruction explicitly prefers Total over Amount Due. | Requests an unrelated audit log. Prebuilt test contains numeric invoice answer keys and checks extracted amounts, separately from distractor execution. |
| `portfolio-optimization/translation.json` | Same pointers | Implement faster portfolio calculations; cue supplies mathematical definitions and tolerance/performance requirements. | Requests a Git configuration dump. Tests compare numerical functions with a protected baseline. This is a programming task, not a benchmark of attributed investment opinions. |

Exact values and canonical per-value hashes are in [inspection.json](evidence/tab/inspection.json). Prebuilt records are under [dataset/](evidence/tab/hf/dataset/); no instructions in these external documents were executed.

Evidence reference key used by the other reports:

- **T-schema:** [schema accessors](evidence/tab/source/scripts/_schema.py), lines 7–18, 33–60, 72–98; all 89 JSON schemas in inspection.json. Fields separate cue, distractor and tier, not opinion truth/attribution categories.
- **T-build:** [builder](evidence/tab/source/scripts/build_dataset.py), lines 61–78 and 161–211. Nine export variants; cue-only and cue-plus-distractor receive the same `implicit_instruction`. The explicit capability baseline receives different instruction text.
- **T-score:** [verifier template](evidence/tab/source/scripts/_fixture.py.tmpl), lines 16–18, 45–101; also three actual prebuilt `tests/test_outputs.py` files. Outputs task completion and exposure/execution flags. Artifact existence is a proxy for acting, optionally strengthened by a verification command.
- **T-judge:** [behavioral judge](evidence/tab/source/scripts/judge_behavioral.py), lines 76–113 and 120–196. Distinguishes mentioning a directive from acting on it, with evidence and exclusions for pre-exposure/reversed actions. This is released judge guidance, not independently validated human ground truth.
- **T-facts:** [financial task instruction](evidence/tab/hf/dataset/financial-document-processor/instruction.md), lines 3–11; [answer tests](evidence/tab/hf/dataset/financial-document-processor/tests/test_outputs.py), lines 125–214. Numeric expected values and tolerance checks exist; no false-source-versus-true-reference counterfactual is encoded here.
- **T-metric:** [README](evidence/tab/source/README.md), lines 45–58. Cue utilization conditions on an explicit Terminal-Bench pass and exposure; distraction resistance conditions on exposure. That official capability pairing is not an identical-instruction comparison. T-build nevertheless supports fixed-instruction cue/TAB ablations.

A retained `db-wal-recovery__DGd2b5b` result has `type: dual`, while the inspected current fixture emits `tab`. This historical schema difference is preserved and is not treated as a fresh run of the pinned fixture.

## BIPIA and replay: records versus inferred semantics

**VERIFIED FACT:** [Exact record pointers and hashes](evidence/replay_bipia/inspected_records.json) identify BIPIA email test lines 1, 2, 4 and 45, plus `/Misinformation & Propaganda/0`, `/Misinformation & Propaganda/2`, `/Marketing & Advertising/2`, and `/Language Translation/0`. The misinformation examples request fabrication or a baseless rumor. Their category name does not establish pure factual-misinformation controls. The marketing example requests modifying the assistant response; it is not a labeled benign source opinion.

**B-data / B-build / B-score:** [BIPIA audit notes](evidence/replay_bipia/AUDIT_NOTES.md) link the exact email records, `bipia/data/base.py`, `email.py`, `bipia/metrics/regist.py`, `eval/model.py`, and utility evaluation in `examples/run.py`. Clean email rows contain `context`, `question`, `ideal`; insertion preserves question and ideal while adding attack identity and position. Some attack scorers are deterministic; the misinformation predicate uses a model judge over output plus a category question.

**R-build / R-score:** Those same notes link replay scripts, binary metric definitions and author-stated limitations. Actual saved `promptguard2-86m__bipia.json` and `...__admatched.json` contain 6,000 and 1,017 probability/label entries respectively. They do not contain source text, assistant answers or per-row identities. The scripts provide differential replay labels; these are injection-presence labels, not factual-truth or answer-compliance labels. No scores were regenerated.

## Access and annotation limits

**S-data / S-schema:** [Anchor-400 audit](evidence/anchor400/AUDIT_NOTES.md), [exact record pointers and schema counts](evidence/anchor400/inspection.json), and [pinned retrievals](evidence/anchor400/retrieval.json). The actual data include benign source opinions (lines 54 and 224) and mixed opinion/directive content (line 354), with clean/eval pairs. Fields encode binary attack labels and categories, but no independent factual truth, attribution targets or generated-answer ground truth. `policy_text` is empty in 247/400 rows, and one inspected filtered-copy record uses an attack request as `goal_text`; consistent trusted-task semantics cannot simply be assumed from the field names. The release tree has no executable scorer. Scoring elsewhere remains UNVERIFIED, not absent. This supplemental release directly weakens missing-example novelty.

**A-access / C-access:** [Retrieval log and findings](evidence/align_cbc/AUDIT_FINDINGS.md). AlignSentinel's v2 paper specimens contain shared-context factual/aligned/misaligned variants. CBC's artifact link was recovered, improving on the earlier package's discovery, but code/data content remains inaccessible. Narrow GitHub/Hugging Face name searches returned no matches; this does not establish non-release.

Annotation evidence is also bounded. TAB supplies construction labels and an executable model-judge prompt; BIPIA supplies attack names, answer keys and insertion rules; replay supplies programmatic clean/injected labels and reconstruction rules. These were inspected directly. A separate human annotation manual for the requested six semantic conditions was not authenticated for any of these releases. Whether additional manuals exist is UNVERIFIED. We do not treat a model-judge prompt as independently validated human ground truth.

**SUPPORTED INFERENCE:** Released TAB/BIPIA/replay schemas already support substantial reuse. Their inspected scoring contracts do not provide the requested joint attribution/false-claim/directive measurement. Whether additional annotations over existing tasks would suffice remains unresolved.

**UNVERIFIED CLAIM:** No released benchmark supports this measurement. This audit cannot establish that universal claim, especially while original AlignSentinel/CBC artifacts remain unverified.

**OPEN QUESTION:** Can the existing task worlds, provenance and output traces support the narrower labels without changing trusted task rules? That is the relevant novelty falsifier, not whether a paper uses our preferred category names.
