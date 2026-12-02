# Regression results

`.venv/bin/python -m pytest tests/test_nps_firewall_v02.py tests/test_nps_firewall.py -q` passed **29 tests and 11 subtests**. The command output is preserved in `results/regression_tests.txt`. The v0.1 authorization tests remained green. `python3 -m compileall -q nps_firewall experiments/nps_firewall_v02` passed.

The v0.2 mocked tests cover strict response parsing, empty and multiple actions, spoofed authority fields, unknown and missing fields, malformed JSON, truncation, HTTP failure, token/timing accounting, call limits, policy forwarding, positive controls, and common structured transport. Actual local-model behavior is recorded separately in the real-call ledgers. The repository-wide historical suite was not claimed as passing; v0.1 previously encountered unrelated dependency/import collection errors.
