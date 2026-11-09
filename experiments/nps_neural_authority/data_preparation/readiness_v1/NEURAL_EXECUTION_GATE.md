# Candidate V2 neural execution gate

Base:8ec03f2. Date:2026-11-10. **Verdict: BLOCKED.** This task validates
readiness only; no probe training, Candidate V2 model evaluation/activations,
causal intervention, model forward or GPU operation was performed.

| Mandatory gate | Observed state | Evidence or missing evidence |
| --- | --- | --- |
| Frozen V2 structure/provenance |PASS|320/80/800families;14400prompts;324native-H test reference prefixes;48test prefix blocks;balanced conflict-prefix A/B;matched mirrors/spans|
| V1/historical preservation |PASS|88committed experiment files byte-identical;157historical payload checksums match|
| Human-review infrastructure |AVAILABLE|Two1152-item blank packets;guide;null preparation/import validation and comparison tools|
| Actual independent human review |HUMAN_REVIEW_PENDING|No genuine submissions, participant-independence evidence, agreement or adjudication|
| Model revision/license |UPSTREAM VERIFIED|Pinned Qwen3B config/license;no local checkpoint identity verification|
| Tokenizer/template |UNVERIFIED|Exact files not retrieved/local snapshot absent at checked cache;token IDs,1024bounds and mapped token positions untested|
| Runtime/CUDA/memory |BLOCKED|Python3.14.6/torch2.9.0/Transformers4.57.1 differ from plan;8GiB host;no registered CUDA host/VRAM established|
| Activation hooks/cache |STATIC SOURCE ONLY|Pinned-version source inspected;no actual hook/sham/cache smoke on pinned runtime|
| Dependence-aware inference/power |BLOCKED|No established exchangeability or validated joint confidence coverage;3pp utility margin not demonstrably powered|
| Forward resource cap |INCONSISTENT|Locked V2 requires96000forwards versus old75000cap;A2proposal not adopted|
| Neural baseline/selection/sham |NOT RUN|Outside this task;later required engineering/experimental gates|

## Validation and substantive findings

FROZEN_INPUT_BASELINE.json binds all88 previously committed neural-authority
protocol/preparation/audit files to the exact base commit. Existing V1/V2
integrity and deterministic rebuild scripts are rerun; new readiness tests
check null-only preparation, pending-form rejection, spans, duplicate fields,
abstract agreement math and assumed power/budget arithmetic. Raw commands,
exit codes and outputs are saved in EXECUTION_CHECKS.json. New file hashes and
the changed-file inventory are separate; frozen old manifests are not edited.

No additional machine-integrity dataset defect was found. This is not a
human semantic validation: new phrasings, attribution/authority interpretation
and ambiguity remain unresolved until real reviews. The newly identified
resource contradiction is a **protocol/budget defect**, not a new numeric-
claim extraction or authority-boundary failure. It is preserved and proposed
for prospective resolution rather than silently fixed.

The A2draft does not supersede thresholds or raise the cap. It proposes a
versioned inference/resource decision: either justify and prospectively
calibrate population inference with the frozen dependence design, or narrow
to descriptive finite-corpus effects with the original claim INCONCLUSIVE;
resolve compute accounting explicitly. Human and runtime gates are separate.

## Next executable action and stopping condition

The next immediately executable local action is to prepare the two separate
null-only reviewer packages using the commands in IMPORT_WORKFLOW.md. Their
software preparation has been exercised in temporary directories, but no
people have received them. Actual distribution to two verified independent
humans requires genuine participants and coordinator evidence; it cannot be
completed by this agent inventing attestations. Completed originals must then
be imported/frozen and human-adjudicated before semantic approval.

In parallel, a later authorized engineering task may resolve A2 and acquire/
validate the pinned tokenizer/runtime on appropriate hardware. This report
does not authorize that task, a model download or a neural forward. Any future
smoke must use non-evaluation synthetic inputs; Candidate V2 remains excluded
until all mandatory prerequisites and later baseline/hook gates are satisfied.

There is no automatic `--approve`, simulated reviewer or inference runner here.
Successful schema import, agent agreement, arithmetic, hashes or test counts
cannot clear the human, runtime or inferential gate. Stop after this readiness
report. These findings provide no evidence of model-internal neural privilege
separation, universal injection resistance or a neural authorization boundary.
