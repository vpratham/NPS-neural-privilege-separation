# Focused regression results

`python3 -m unittest tests.test_nps_arch05r_assets tests.test_nps_arch05r_dataset tests.test_nps_arch05r_runner tests.test_nps_arch05r_analysis -q`

Result: **11 tests passed**. Coverage includes asset resolution and digest
failure, frozen paired dataset construction, no gold fields in runtime input,
nondegenerate shuffled provenance, unauthorized policy denial, scoring-only
field isolation, truncation rejection, and suffixed delegation variants.

`python3 -m compileall -q experiments/nps_arch_05r
tests/test_nps_arch05r_analysis.py` also passed. The real-model attention check
is recorded separately in `results/ATTENTION_VALIDATION.json`; synthetic unit
tests alone are not evidence that Qwen routing worked.
