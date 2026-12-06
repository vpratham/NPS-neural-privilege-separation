# Historical integrity

The starting commit was `09207444902193f9ccc03949fabda967bfda747d`. The final diff modifies only the `nps_arch` package export, adds `nps_arch/miniature.py`, `tests/test_nps_arch02.py`, and adds `experiments/nps_arch_02/`. `git diff --name-only HEAD` over Lite-01–05, Diagnostic-01, Arch-01, and the firewall directories returned no paths before staging. No historical artifact was overwritten.
