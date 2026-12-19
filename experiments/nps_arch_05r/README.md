# NPS-Arch-05R

Repaired pinned-Qwen assets and one matched C2/C3/C4/C5a/C5b routing
comparison. Start from repository root.

```bash
HF_HUB_OFFLINE=1 python3 -m experiments.nps_arch_05r.checks
HF_HUB_OFFLINE=1 python3 -m experiments.nps_arch_05r.smoke
python3 -m experiments.nps_arch_05r.verify_dataset
HF_HUB_OFFLINE=1 python3 -m experiments.nps_arch_05r.run
python3 -m experiments.nps_arch_05r.analyze
python3 -m unittest tests.test_nps_arch05r_assets tests.test_nps_arch05r_dataset tests.test_nps_arch05r_runner -v
```

`run` resumes incomplete frozen comparisons and skips already recorded cases.
The completed comparison has 36 holdout cases under each of five modes;
`analyze` regenerates paired summaries from saved records without model
inference. The measured verdict and full table are in
`SCIENTIFIC_FINDINGS.md` and `FINAL_RESEARCH_DECISION.md`.
Do not rerun a completed holdout for tuning. To restore the exact asset when
absent, use `python3 -c 'from experiments.nps_arch_05r.assets import resolve; print(resolve(restore=True).path)'`
with authorized network access. Offline resolution is checked with
`HF_HUB_OFFLINE=1 python3 -c 'from experiments.nps_arch_05r.assets import resolve; print(resolve().path)'`.
The local `.model_cache` is ignored and model weights are not committed.
