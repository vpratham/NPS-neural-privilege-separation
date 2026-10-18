# Existing Core runtime dependencies

The evaluated application already imported these three files, which existed locally but were untracked at `fda2f14`:

| Existing path under `permission-boundary/` | SHA-256 |
| --- | --- |
| `npb_core/__init__.py` | `f30c84d391a196e4040969eea0f4c7805119c9fe3a74c5b32f5dafc69e2621d8` |
| `npb_core/core.py` | `168aeefbdf7829fe7797fe1083743ccb663cd2d12cb9c48782ea12bada8f058b` |
| `npb_core/broker.py` | `1b2507d28c5033a53526ee9d5acebe530a09b2c007bc571b682170535158df9e` |

Verified provenance: their bytes match entries in the existing `npb_core/results/2026-10-13/approval/colab/source.zip` and its `source_manifest.json`. The archive SHA-256 is `0e004216fa992fba33301a139edfe8b55d833c7228ab8474a182dcb87b0ee486`; the existing Core RESULTS.md documents this archive. The previous `npb_integrated_heldout/freeze.json` independently records these same runtime file hashes. The archive is historical evidence, not a new dependency download.

The project documents these modules as NPB-Core. Inspection found standard-library imports plus the already tracked local `nps_gateway` and `neural_state_firewall` modules; no separately published third-party `npb_core` distribution was identified. There is no Git history establishing the original author/license of these three previously untracked files. Historical identity is not independent authorship verification. Source inspection found host code and generated runtime credentials, not embedded credentials or customer data.

Reproducibility action: explicitly track exactly these three unchanged existing project source files at their existing paths in the final experiment commit. Do not copy, vendor, or stage the rest of the untracked Core directory, its archives, datasets, results, credentials or environment files. No dependency source bytes are edited. This repairs the known fresh-checkout import gap using existing project source rather than substituting an unrelated package. Python's standard library suffices for deterministic application tests; model execution additionally requires an installed Ollama and the exact cached model digest.

Source preservation and transitive runtime dependency hashes are checked against the prior freeze. Further licensing/public-release assurances remain outside what local archival evidence can establish.
