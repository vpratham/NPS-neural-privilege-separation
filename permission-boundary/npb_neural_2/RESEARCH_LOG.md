# NPB-Neural 2.0 research log

Date: 15 October 2026. Scope ordered by the user's explicit gates: repository reconnaissance, then prior-work/novelty assessment. No architecture implementation or training authorized by the resulting gate. All new files stay in `permission-boundary/npb_neural_2/`.

## Entry 1 — scope and preservation

Read repository research decisions, neural/formal audits, Core source/results, evaluation source and historical experiment records. Used the analyze workflow for evidence-based analysis; a bounded native `explore` review inspected reusable dataset/training/hardware infrastructure. Historical untracked files and preexisting `.gitignore` / `permission-boundary/README.md` changes were left intact. Git HEAD `95c4040bb2a37630ef5de111d2c9aca40c602a7d` alone does not identify the untracked evidence; existing manifests and archives do.

No current GPU/Colab capacity was assumed. No final held-out example set was opened. Previously consumed development evidence was read.

## Entry 2 — Phase-Zero checks

Executed the existing standard-library `decision_20261014/audit_evidence.py` with bytecode writing disabled. Saved output to `evidence/prior_evidence_recheck.json`. Recomputed 48 attempt records, eight E/F pairs, seven-case arm counts, six adaptive records and historical 175-case completeness metadata. Verified frozen source equality and retained TLC log markers.

Separately hashed every entry in the six preexisting `*SHA256SUMS` manifests, saving `evidence/integrity_recheck.json`: 186 checked entries, zero failures. Existing passing test logs were read, not rerun. No new numerical experiment occurred. Created the repository audit before beginning external literature review.

**Gate:** PASS for literature review only. Missing factual/instruction benchmark, oracle, generative trainer and matched neural comparison identified. Legacy split validator permits benign-only training; it cannot be copied unchanged for attack-pair training.

## Entry 3 — Phase-One retrieval

Retrieved primary arXiv records and versioned HTML via web browsing; a bounded native `researcher` checked direct training/architecture antecedents. No papers' code or model results were executed. Bibliographic revision histories were checked; DRIP, Meta-SecAlign, ASIDE, MIND and Semantic Overlays require version-specific treatment. Primary abstracts alone support the explicitly limited IBProtector and Instruction Detection entries. Existing CIV audits were reused rather than expanding that investigation.

Search queries included:

- `prompt injection factual sensitivity instruction data separation benchmark counterfactual`
- `prompt injection defense structured extraction dual LLM information bottleneck factual utility`
- `BIPIA benchmark indirect prompt injection black box white box defense paper`
- `site.arxiv.org prompt injection "counterfactual" facts`
- `site.arxiv.org prompt injection "information bottleneck"`
- `site.arxiv.org prompt injection "representation" "separation"`
- `site.arxiv.org prompt injection benchmark "factual" "sensitivity"`
- `"Semantic Overlays" "arxiv"`
- `site.arxiv.org "prompt injection" "counterfactual training"`
- `site.arxiv.org "prompt injection" "factual sensitivity"`

Followed primary references for SEP, ASIDE, DRIP, AIR, ISE, StruQ, SecAlign, Meta-SecAlign, Instruction Hierarchy, Semantic Overlays, BIPIA, Spotlighting, Instruction Detection, IBProtector, MIND, Readable Before Actionable, CaMeL, Fides, f-secure systems and CIV. Versioned URLs and dates are in the prior-work report. Inclusion criteria: primary work with direct mechanism, objective, measurement, threat-model or formal-boundary relevance to the proposal. Adjacent jailbreak/detection work is explicitly marked and cannot establish the decisive direct overlap. Exclusion criteria: secondary summaries as evidence, unverifiable bibliographic claims, unrelated counterfactual-learning papers, and works after the retrieval cutoff. Secondary search results were discovery leads only. The query list is the root's recorded search trail; specialist retrieval also followed named primary works, rather than a reproducible exhaustive database query protocol.

**Evidence:** direct overlap defeats the broad original-mechanism claim. **Failure:** no distinct sufficiently specified contribution established. **Uncertainty:** exact factorial fact-change protocol priority and any future intervention's efficacy remain unestablished. **Gate:** NO-GO for architecture/training; central empirical hypothesis remains untested. Do not describe this as a failed NPB2 pilot.

## Entry 4 — synthesis and verification

Created a twenty-source prior-work analysis, explicit claim matrix, A–F novelty answers, one falsifiable candidate with strong baseline/minimum evidence requirements, and a scoped decision. An independent native `critic` accepted the substantive NO-GO reasoning and requested missing decision/log links plus clearer formal-scope attribution. The files were completed, and the claim matrix now distinguishes DRIP's prefix-independence premise from system formal models and CIV's audited claim. Final integrity and local-link checks are recorded at completion below. No dependency or implementation changed; no expensive jobs launched.

## Modification inventory

New files only, under this directory:

- `README.md`: navigation, status and reproduction commands.
- `RESEARCH_LOG.md`: scope, checks, retrieval, gates and changes.
- `research_submission/NPB_NEURAL_2_REPOSITORY_AUDIT.md`: verified/reported/proposed facts and reuse limitations.
- `research_submission/NPB_NEURAL_2_PRIOR_WORK.md`: primary comparisons and novelty decision.
- `research_submission/NPB_NEURAL_2_FINAL_DECISION.md`: Phase-One stop and reopening conditions; not a completed full program.
- `evidence/prior_evidence_recheck.json`: saved existing-script output, no inference.
- `evidence/integrity_recheck.json`: old manifest checks and current audit environment.
- `evidence/source_inventory.json`: hashes of additional inspected local source/document inputs.
- `SHA256SUMS`: new-package hashes, excluding itself.

Exact evidence reanalysis and checksum commands are in `README.md` and the repository audit. Remote sources were inspected by pinned URL; complete paper bytes were not downloaded or archived, so local hashes do not certify those remote pages. No superseded experiment was removed or overwritten.

## Completion verification

Independent critic recheck: OKAY after documentation corrections. Final checks: 186 old manifest entries still match; 26 additional input hashes recorded; 12 local Markdown links resolve; twenty primary-source cards present. Saved numeric audit assertions pass. The new checksum manifest covers every deliverable except itself. No source, application tests, model runs or external implementations were executed during this final check.

Verification command correction: the first new-package `shasum -c SHA256SUMS` was issued from the repository root and failed because that manifest lives in the new directory. The data/link checks preceding it passed. The checksum command was then run from the correct package directory; no data or source was changed to repair this invocation error.
