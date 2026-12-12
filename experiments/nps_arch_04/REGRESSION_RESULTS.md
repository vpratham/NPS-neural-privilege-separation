# Regression results

`python3 -m unittest discover -s tests -p 'test_nps_arch*.py' -q` passed
37 tests, including six Arch-04 tests and a real multi-window model call.
`python3 -m compileall -q nps_arch/pretrained_extractor.py experiments/nps_arch_04`
passed. The initial multi-window batching failure and score-only F1 correction
remain documented in `SECURITY_LIMITATIONS.md`; both have focused regression
coverage. Repository-wide tests were not claimed.
