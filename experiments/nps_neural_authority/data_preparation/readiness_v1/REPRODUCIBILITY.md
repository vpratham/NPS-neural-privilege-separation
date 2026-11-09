# Candidate V2 readiness reproduction

Starting commit8ec03f2cf7433ac7fd7ed55b834cb092677265cf onmain. All new work is
isolated in readiness_v1. FROZEN_INPUT_BASELINE.json binds the88previously
committed neural-authority files; no original source, candidate, packet,
checksum inventory or prior report was edited. Unrelated dirty/untracked work
was present and is left unstaged. Exact new-file inventory/hashes accompany
this directory. No weights, activations, human judgments or real submissions
are added to Git.

## Actual environment and source retrieval

RUNTIME_ENVIRONMENT.json records metadata-only inspection of the current
interpreter/cache; OTHER_INTERPRETERS.json records the two repository venvs.
The RAM query initially failed in the sandbox; approved `sysctl -n hw.memsize`
returned8589934592. CUDA/torch/model modules were not imported or initialized.
No package was installed and no tokenizer/checkpoint asset was downloaded.
PRIMARY_SOURCES.json records primary URLs and verified versus failed retrievals;
no exact remote-file hashes are claimed from normalized web text. DERIVED_MEMORY
is architecture arithmetic, not an observed allocation/peak-memory run.

## Lightweight software and integrity checks

Run from repository root:

```sh
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation/readiness_v1 -v
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation/tests -v
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation -p 'test_*.py' -v
python3 experiments/nps_neural_authority/data_preparation/readiness_v1/verify_readiness.py
python3 experiments/nps_neural_authority/data_preparation/verify_candidate_v2.py
python3 experiments/nps_neural_authority/data_preparation/verify_prefix_audit.py
python3 experiments/nps_neural_authority/data_preparation/reproduce.py
```

The three suites contain11new readiness tests,14original tests and13prefix/
repair tests,38total. Actual final commands, exit codes, timings and stdout/
stderr are in EXECUTION_CHECKS.json. The original verification code compares
13V2candidate files and8V2audit files to exact local rebuilds; V1 and its audit
are also reproducible. No corpus/source repair is performed on failure.
readiness verification is supposed to exit0 while reporting **BLOCKED**:
evidence consistency is different from passing neural execution gates.

`human_review.py prepare` and import/compare commands are in IMPORT_WORKFLOW.md.
Only null form generation, pending-form rejection, spans and abstract math
are currently exercised; no successful real human import is claimed. The
two master packets remain untouched and hash-bound. Future returned originals
must be submitted by real people and archived separately before discussion.

Power arithmetic can be reproduced at a new output path:

```sh
python3 experiments/nps_neural_authority/data_preparation/readiness_v1/power_readiness.py --output /tmp/nps-readiness-power-new.json
```

Compare it to POWER_SENSITIVITY.json. It reads the frozen graph and uses only
declared variance/correlation scenarios, not simulated model/human responses.
Runtime inventory uses the externally observed RAM value explicitly:

```sh
python3 experiments/nps_neural_authority/data_preparation/readiness_v1/inspect_runtime.py --host-ram-bytes 8589934592 --output /tmp/nps-runtime-inventory-new.json
```

Use the actual measured RAM value on a different host; do not misrepresent
the example Mac value as a new measurement. Environment inventory/timestamps
naturally differ across hosts. No runtime lock or GPU smoke is certified.

## Limits and development failures

The first new readiness self-check failed on integer-versus-JSON-string
histogram keys, fixed in the new calculator without changing the saved
numerical artifact or any frozen input. DEVELOPMENT_LOG.md records it.
No genuine positive human-import path, final human adjudication, joint
bootstrap coverage calibration, pinned tokenization or model hook smoke ran.
The A2resource/statistics draft is proposed, not adopted. No script here can
start inference or treat attestations as verified human identity.
