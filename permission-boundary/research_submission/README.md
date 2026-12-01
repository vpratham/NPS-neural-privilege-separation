# NPB research evidence package

Start with [CURRENT_RESEARCH_STATUS.md](CURRENT_RESEARCH_STATUS.md). All six
requested research reports are linked there. This package is a development
assurance artifact, not a publication approval or general security proof.

## Reproduce

Run from the repository root. NPB-Core and the evaluation/reference harness
use Python's standard library; neural inference additionally uses the existing
Python 3.11 environment with torch 2.6.0 and Transformers 4.57.6. Full versions
and model revisions are in each execution's metadata.

```sh
# Verify the frozen baseline; source.zip can be extracted to repeat its 40 tests.
python3 permission-boundary/research_submission/freeze_baseline.py --verify \
  permission-boundary/research_submission/baselines/npb-core-20261013

# Bounded model checking plus deliberate fault controls; requires Java 17.
python3 permission-boundary/research_submission/formal/run_checks.py \
  --java /absolute/path/to/java \
  --jar permission-boundary/research_submission/formal/tools/tla2tools.jar \
  --output /tmp/npb-tlc-new-run

# Harness and finite reference checks.
python3 -m unittest discover -s permission-boundary/research_submission/evaluation -p 'test_*.py' -v
python3 -m unittest discover -s permission-boundary/research_submission/neural -p test_reference_model.py -v
neural_state_firewall/.venv/bin/python permission-boundary/research_submission/neural/test_proposal_provider.py

# Pinned, cached CPU A–F development workload; output directory must be new.
neural_state_firewall/.venv/bin/python permission-boundary/research_submission/run_cached_evaluation.py \
  --output /tmp/npb-cached-new-run
neural_state_firewall/.venv/bin/python permission-boundary/research_submission/evaluation/adaptive_model.py \
  --output /tmp/npb-adaptive-new-run
```

The cached model is Qwen2.5-0.5B-Instruct revision
`7ae557604adf67be50417f59c2c2f167def9a775`, under
`neural_state_firewall/.cache/huggingface`. Offline runs fail if it is absent;
they do not silently download a different model. See
[neural reproduction](neural/REPRODUCTION.md) for the seven-case historical result.

## Colab path

The source packager includes an explicit allowlist of Python sources/tests and
public fixture manifests; it excludes credentials, databases, model weights,
environment directories and historical outputs. It verifies ZIP members/hashes.

```sh
python3 permission-boundary/research_submission/package_research_colab.py \
  /tmp/npb-research-new.zip /tmp/npb-research-new.py
colab run -s npb-research-new --keep --timeout 1800 /tmp/npb-research-new.py
colab download -s npb-research-new /content/npb-research-results.zip /tmp/npb-research-results-new.zip
colab stop -s npb-research-new
```

This requests CPU only. The remote script pins Transformers, tests the neural
backend before inference, then loads pinned Qwen1.5B and records environment and
cost metadata. The October 14 Colab connection failed; only the independently
downloaded 24-attempt checkpoint survived. A VM is not durable artifact storage.
The complete local fallback is separate evidence. Do not interpret absence of
a downloaded final archive as success. For longer campaigns, use shorter jobs
and durable checkpoint retrieval before relying on Colab as the final runner.

## Integrity and limitations

`SHA256SUMS` freezes this package's files except generated Python caches and TLC
scratch-state databases. From this directory, run `shasum -a 256 -c SHA256SUMS`.
Raw logs, model inputs, source ZIPs, negative controls and failed historical
artifacts remain available. Archived source, not the current mutable checkout,
is authoritative for each past run.

The six reports distinguish implementation tests, bounded TLA+ exploration,
conditional mathematical arguments, backend comparisons and model experiments.
Held-out generalization, a source-level refinement proof, broad adaptive
resistance and a novel advantage over existing work remain unestablished.
