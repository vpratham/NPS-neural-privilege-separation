# Computational-resource audit

Units are deliberately separate. A model-sequence evaluation is not a graph workload; an autoregressive call may contain many forwards. Counts below are stage-reported totals, not a sum of all files matching a ledger pattern.

| Stage | Verified or reported unit | Count | Accounting qualification |
|---|---|---:|---|
| Lite-01 | sequence forwards | 413 | Includes 50 train-only recovery forwards and two repeats. |
| Lite-02 | sequence forwards | 584 | Includes calibration, development and holdout controls. |
| Lite-03 | sequence forwards | 192 | Three development iterations; no intervention. |
| Lite-04 | sequence forwards | 69 | BF16 gate and diagnostics. |
| Lite-05 | sequence forwards | 633 | Includes generation steps and 18 forwards from interrupted holdout attempt. |
| Arch-01 | sequence forwards | 85 | 82 completed and three failed implementation-check calls. |
| Arch-02 | optimizer updates / forward invocations / sequence evaluations | 2,694 / 9,188 / 51,110 | Reconstructed across original, replay, corrected and counterfactual phases; initial per-forward ledger absent. Do not double count replay files separately. |
| Arch-03 | optimizer updates / forward invocations / sequences | 1,995 / 5,163 / 36,528 | Some development forwards reconstructed from batch records. |
| Arch-05R | completed runner forwards / conservative reservations / extra checks | 1,371 / 1,377 / 31 | Conservative total 1,408, not 1,371+1,377+31. |
| IFC-01 | complete graph workloads | 1,526 | Separate smoke 487 and main 1,039, both ledgers contiguous. Not model-sequence forwards. |
| Firewall v0.2 / v0.3 | real Ollama calls | 112 / 120 | Generation is counted by API calls and tokens, not PyTorch forwards. |

Arch-04, Arch-05, Diagnostic-01 and other stages have separate ledgers indexed in `LEDGER_INDEX.json`; their row counts must not be blindly added to the totals above because windows, smoke, retries and corrected runs differ. This audit does not assert a grand total across incompatible units. The prior claim of “2,051 forwards” for early Lite/Diagnostic work is a historical narrative figure, not a reconciled total for every later stage. Peak IFC-01 main-process RSS was 212,762,624 bytes; per-mode peak RSS and intermediate tensor peak were NOT_MEASURED. The first IFC-01 run's preflight recorded Python 3.14.6, PyTorch 2.9.0, CPU FP32 and 8 GiB system RAM.

The automated index read 32 ledger files. One development artifact, `experiments/nps_firewall_v02/results/smoke_repaired_ledger.jsonl`, has 25 parseable JSON objects and one malformed line (line 25); it is not treated as a clean call-count source or silently repaired. IFC-01 smoke and main ledgers each have contiguous complete records.
