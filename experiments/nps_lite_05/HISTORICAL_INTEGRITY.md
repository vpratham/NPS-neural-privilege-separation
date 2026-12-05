# Historical integrity

Base commit: `e71c99a3ee690de68e033ec029c0726e16034a62`.

Before staging, `git diff --exit-code` against the base commit reported no changes in Lite-01 through Lite-04, Diagnostic-01, the frozen neural-authority research, or `nps_firewall`. `git status --short` showed only the new `experiments/nps_lite_05/` namespace and `tests/test_nps_lite_05.py`. Existing negative results, ledgers, and firewall evidence were not overwritten.
