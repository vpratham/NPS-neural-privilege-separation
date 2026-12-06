# Focused verification

Final commands:

```bash
python3 -m unittest -q tests.test_nps_arch tests.test_nps_arch02 tests.test_nps_arch03
python3 -m compileall -q nps_arch experiments/nps_arch_03
```

The Arch-03 tests cover generator determinism and split integrity, unique requested-source evidence, exact span/source alignment, held-out value representation, counterfactual relabeling, no gold-span inference inputs, model output shapes, query/document sensitivity, padding, gradients, and source-ID validation. Actual training and tiered inference results are recorded separately.

Final execution: **31/31** focused Arch-01/02/03 tests passed; compilation succeeded; all result JSON/JSONL files parsed; the frozen dataset SHA matched its manifest. The two-update pre-freeze dataset defect and corrected one-update smoke remain in the ledger.
