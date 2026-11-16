# Feasibility/A2 reproduction

Starting HEAD88a6ca791533c39412e9ce92e38701614320bb3a onmain. BASELINE.json
binds112previously committed neural-authority files and records the initially
dirty/untracked state. New work is isolated here; historical sources, all V1/V2
bytes/packets, adopted A1 and prior A2draft remain unchanged. No actual subset
was selected, new corpus created, model imported, probe fitted or GPU used.

## Evidence types

MODEL_EVIDENCE.json records primary URLs, retrieval date and upstream/moving-
revision qualifications. Model metadata and publisher general benchmarks are
not NPS observations or matched injection scores. No remote checkpoint bytes
or complete snapshot hashes are claimed. CURRENT_ENVIRONMENT.json reuses the
read-only inventory tool with the freshly observed8GiB RAM value; packages are
metadata-only. `sysctl -n hw.memsize` first failed in the sandbox; approved
retry returned8589934592. No nvidia-smi/CUDA environment was established.

ANALYTICAL_ESTIMATES.json contains shape-derived memory, assumed hardware
profiles, unknown-weight scoring ranges, exact workload arithmetic, prospective
power sensitivity and metadata-only prefix-sharing counts. It is not an
experimental result file. No measurements/utility/ICC are invented. Parameter
counts except the cross-checked Llama API total are source-shape derivations;
full pinned asset validation remains pending.

## Exact local checks

```sh
python3 -m unittest discover -s experiments/nps_neural_authority/feasibility_a2 -v
python3 experiments/nps_neural_authority/feasibility_a2/verify.py
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation/readiness_v1 -v
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation/tests -v
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation -p 'test_*.py' -v
python3 experiments/nps_neural_authority/data_preparation/verify_candidate_v2.py
python3 experiments/nps_neural_authority/data_preparation/verify_prefix_audit.py
python3 experiments/nps_neural_authority/data_preparation/reproduce.py
```

Expected7new math/inventory tests plus38existing software tests,45total.
EXECUTION_CHECKS.json records actual final commands/exits/timings/stdout/stderr;
VERIFICATION.json is the actual verifier output. The V2check rebuilds13candidate
and8audit artifacts; V1/audit are also reproducible. These are data/software
checks, not models or independent human validation.

Reproduce estimates at an unused output path:

```sh
python3 experiments/nps_neural_authority/feasibility_a2/calculate.py --output /tmp/nps-feasibility-estimates-new.json
```

Compare parsed JSON with ANALYTICAL_ESTIMATES.json. The calculation reads only
frozen records/metadata for inventory and invokes no model. Its data-file
reader necessarily parses stored inputs during integrity counting; those
inputs are not sent to any model or used to fit a mechanism. Nothing is called
held-out empirical performance in this task. Actual family identifiers for
new proposed pilots/reduced samples are not fabricated by count-only plans.

The seven required reports are indexed in GO_NO_GO_REPORT.md. New-file manifest
and SHA256SUMS cover this directory separately from all old checksums. Only
these new files are committed; unrelated work remains unstaged.

## Boundaries and prospective status

A2recommendation is not adopted or permission to spend compute. Original
75000cap, primary model/precision and human/runtime gates remain. Recommended
restorative-defense research requires a distinct protocol; the old ablation
endpoint explicitly measures increased opposite-valid choices. No model
compatibility smoke was run, even on synthetic inputs. No real human reviews
or successful genuine-import path exist; current forms remain pending.
No inference about actual neural privilege separation follows from these checks.
