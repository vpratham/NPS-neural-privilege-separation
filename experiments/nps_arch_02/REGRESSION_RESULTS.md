# Regression evidence

`python3 -m unittest -q tests.test_nps_arch tests.test_nps_arch02` passed **20/20** focused tests on the final code. `python3 -m compileall -q nps_arch experiments/nps_arch_02` passed. The new tests cover protected-state invariance under external and query changes, bridge default denial and source scope, deterministic dataset validation, real gradient flow and weight updates, parameter budget, and no label-specific value mask leakage.

The trained M2 structural check passed 1,000/1,000 random and 1,000/1,000 categorized external mutations in the first run, plus 1,000/1,000 mutations after the trusted-query correction. This is real PyTorch inference, not mocked tensors. A batch-composition diagnostic found protected state exactly equal and maximum plan-logit difference 5.96e−7, with no operation change.
