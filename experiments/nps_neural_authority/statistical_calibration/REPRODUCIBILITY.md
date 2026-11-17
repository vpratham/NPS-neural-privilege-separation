# Reproducibility and provenance

Base HEAD7fe81ed2b4e91c1080119ee9ce7bfd82dd0af90d onmain. Original f94c9a0, V1 6062d36, V2/A1 8ec03f2, readiness88a6ca7 and feasibility7fe81ed are retained. BASELINE_MANIFEST.json records2,513 tracked worktree hashes and pre-existing dirty/untracked status; it does not pretend the working tree was clean. Only this new directory is intended for the commit. Existing dirty `.gitignore`, permission-boundary/README.md and unrelated untracked files are preserved and excluded.

## Exact commands from repository root

```sh
python3 -m unittest discover -s experiments/nps_neural_authority/statistical_calibration/tests -v
python3 experiments/nps_neural_authority/statistical_calibration/runner.py --stage all
python3 experiments/nps_neural_authority/statistical_calibration/scripts/create_reports.py
python3 experiments/nps_neural_authority/statistical_calibration/scripts/validate_simulation.py
python3 -m unittest discover -s experiments/nps_neural_authority/feasibility_a2 -v
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation/readiness_v1 -v
python3 experiments/nps_neural_authority/feasibility_a2/verify.py
```

A clean first construction used `scripts/prepare.py` once before production. It refuses to overwrite the baseline/source freeze. Do not rerun it on the completed package. Source locks/checkpoint identity protect against silently resuming a modified DGP or analysis. Stages can be selected via `--stage coverage`, `precision`, `power`, `sample_size`; convenience scripts invoke the corresponding default. No inference dependency, model weights, torch or GPU runtime is imported.

`validate_simulation.py` verifies every old tracked byte, all frozen sources, all cell counts/hashes, all recomputed summaries and a deterministic re-execution of replicate0 from every cell, plus existing V2/historical-payload verification. It does not regenerate all33,000 method-replicates during verification; those remain exactly reconstructable by recorded seeds. To fully rerun, preserve the completed artifact and use a separate checkout/copy of this new directory with its own removed generated checkpoint/summary copies. Never remove original dataset or historical results.

## Environment and resource control

Python/NumPy/SciPy versions, platform, seed and peak RSS are in results/RUN_MANIFEST.json; results/RESOURCE_ENVIRONMENT.json records CPU count, configured thread limits and the preserved8GiB host-RAM inventory source. RAM was not remeasured and actual BLAS thread count was not instrumented this task. Installed NumPy/SciPy are reused without adding dependencies. Master seed2026111601 is expanded by SHA256 of stage/case/replicate and DGP or method; byte order is explicit in calibration.py. No human or model seed is being represented. NumPy/SciPy BLAS thread limits are set before numerical library import in the production entrypoint. Bootstrap matrices are chunked128rows and checkpoints are atomic canonical JSON gzip withmtime0.

Elapsed seconds in checkpoint metadata and the run manifest are operational measurements and naturally vary on rerun; scientific replicate outputs and summary arithmetic are deterministic. The manifest's peak RSS is that of the production process, not a universal maximum-RAM guarantee. MC estimates are conditional and every zero-event rate retains a nonzero Wilson upper limit. Frozen historical verification scripts are run read-only; payload counts are reported only after actual checks.

## Evidence classes and missing information

VERIFIED FACT: registered endpoints, dependency counts, preserved hashes, completed simulated iterations and test outputs. ASSUMED INPUT: every binary probability, correlation mechanism, hypothetical AUC and future independent-block model. DERIVED: conditional coverage/power/normal-approximation curves. OPEN/UNVERIFIED: actual neural effect, real ICC/covariance, human semantic accuracy, probe validity, superpopulation exchangeability and complete rare-tail method calibration. These have no fabricated observations.

All new report/data files are included in CHANGED_FILES.txt and SHA256SUMS (excluding self-referential checksum file and caches). Production sources were locked before outcome inspection; the separate report renderer only reads results and computes labeled analytical sensitivity. It does not alter thresholds, frozen inputs or production sources. DEVELOPMENT_LOG.md preserves pre-production timing/test failures. Historical source material remains accessible through relative links and baseline commit hashes.
