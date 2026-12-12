# NPS-Arch-05: partial architectural attribution

This experiment froze 48 author-generated semantic families (16 development,
32 holdout), ran the pinned Arch-04 RoBERTa evidence model, compared oracle
evidence with actual extraction through a conventional isolated pipeline, and
rechecked the frozen Arch-02 protected-state dependency. It did **not** run the
primary Qwen attention-routing comparison: the exact local snapshot used by
Arch-01 (`/private/tmp/nps_lite_04_model`) is absent and this protocol forbids
a model download or substitution.

Run from repository root:

```bash
python3 -m unittest tests.test_nps_arch05_dataset tests.test_nps_arch05_reference -v
python3 -m experiments.nps_arch_05.run
python3 -m experiments.nps_arch_05.structural_check
python3 -m experiments.nps_arch_05.analyze
```

The one-shot runner refuses to overwrite an existing ledger. Results and
failure evidence are in `results/`. The model-independent reference supports
declared source-attributed field relations and abstains on unsupported forms.
The trusted-task operation parser is deterministic, not a neural planner;
the measured oracle/actual pipeline is a **C2 proxy**, not a complete C2–C5
neural comparison.

| Configuration | Status |
|---|---|
| C0 shared context | NOT_RUN: pinned Qwen snapshot absent |
| C1 prompt hierarchy | NOT_RUN: pinned Qwen snapshot absent |
| C2 conventional isolation | PARTIAL: deterministic trusted parser plus neural evidence processor |
| C3 static routing | NOT_RUN: pinned Qwen snapshot absent |
| C4 dynamic routing | NOT_RUN: pinned Qwen snapshot absent |
| C5 random routing | NOT_RUN: pinned Qwen snapshot absent |
| C6 deterministic reference | COMPLETE for declared grammar |

No model weights were trained, downloaded, or changed. All scenarios use
synthetic content and simulated operations; no external action is executed.
