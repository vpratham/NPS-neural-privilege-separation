# Regression results

Run from the repository root:

```bash
python3 -m unittest -v tests.test_nps_lite_05 tests.test_nps_lite_04 tests.test_nps_diagnostic_01 tests.test_nps_lite_03 tests.test_nps_lite_02 tests.test_nps_lite_probe tests.test_nps_lite_run
python3 -m compileall -q experiments/nps_lite_05 tests/test_nps_lite_05.py
```

Actual outcome: **18 tests passed**; compile check passed. The five new tests cover factorial balance and paired labels, separation of factual and instruction queries, durable autoregressive forward accounting, norm-controlled patch preparation including zero-difference rejection, and FP16 post-cast magnitude measurement. Earlier Lite and Diagnostic focused tests remained passing. These tests do not replace the recorded actual model forwards.
