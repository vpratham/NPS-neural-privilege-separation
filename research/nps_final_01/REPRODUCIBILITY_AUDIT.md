# Reproducibility audit

| Stage | Classification | Present assets and blockers |
|---|---|---|
| Frozen M1/E1 | Blocked by execution environment / unexecuted | Protocol, candidate data, calibration and E1 blocked-run evidence exist; zero E1 neural forwards. Cannot reproduce a nonexistent confirmatory result. |
| Firewall v0.1–v0.3 | Partially specified | Package, cases, protocol, raw ledgers and benchmark summaries are retained. v0.2/v0.3 require local Ollama `qwen2.5:3b` and version-specific tool behavior; prior development-call concurrency uncertainty remains. |
| Lite-01–05 | Partially specified | Scripts, frozen protocols, local-model revisions, datasets and ledgers exist. CPU precision, template, cached model assets and substantial inference time matter; failed/corrected runs must be retained. |
| Diagnostic-01 | Partially specified | Actual BF16/FP16 and prompt diagnostics are preserved; exact local Qwen snapshot and compatible runtime needed. |
| Arch-01 | Partially specified | Attention wrapper and implementation checks exist; holdout routing comparison NOT_RUN after behavioral gate. |
| Arch-02/03 | Partially specified | Synthetic generators, checkpoints, corrected artifacts and loss curves retained. Initial Arch-02 forward count is reconstructed, and corrected run is a separate exploration. |
| Arch-04 | Partially specified | Pinned RoBERTa manifest, dataset, raw predictions and ledger exist; official checkpoint availability is external to the repository. |
| Arch-05 | Blocked primary comparison | Model-asset failure was preserved; only isolation-proxy diagnostics completed. |
| Arch-05R | Partially specified | Restored asset manifest, frozen cases, raw response/forward ledgers and exact revision exist; local CPU inference took hours and its small synthetic sample is exploratory. |
| IFC-01 | Fully specified for bounded replay | Frozen protocol, seed, PyTorch CPU FP32 code, manifests, raw ledgers, results and focused tests are committed. Its runner refuses to overwrite its ledger; replay in a fresh checkout/copy is required. |

The machine inventory indexes other archival notebooks and the earlier `permission-boundary`/`neuralFirewallV2` branches as separate provenance, not as independently replicated evidence. Historical result existence is not independent reproducibility. The only checks newly run for this consolidation are source/ledger consistency and SVG generation, with no substantive model reruns.
