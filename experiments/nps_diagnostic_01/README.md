# NPS-Diagnostic-01

Targeted local-model debugging of Lite-04's systematic `B` answer bias. The pinned Qwen2.5-1.5B-Instruct snapshot is reused; no model was downloaded for this experiment. This namespace contains only previously inspected development cases. No holdout was evaluated and no activation intervention was run.

Reproduce from the repository root with the verified snapshot at `/private/tmp/nps_lite_04_model` (revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`):

```bash
python3 -m experiments.nps_diagnostic_01.run freeze
python3 -m experiments.nps_diagnostic_01.run bf16
python3 -m experiments.nps_diagnostic_01.run fp16
python3 -m experiments.nps_diagnostic_01.run corrected
python3 -m experiments.nps_diagnostic_01.run minimal
python3 -m experiments.nps_diagnostic_01.run gate
python3 -m experiments.nps_diagnostic_01.run audit --precision fp16
python3 -m experiments.nps_diagnostic_01.run audit --precision bf16
python3 -m experiments.nps_diagnostic_01.analyze
python3 -m unittest -v tests.test_nps_diagnostic_01
```

Run against a fresh `results/` copy. The existing ledger is complete at **160/160** and the runner refuses to overwrite completed phases. `results/FROZEN_MANIFEST.json` was written before model calls; `DIAGNOSTIC_AMENDMENT.json` records the later generation-setting check and conditional gate, while `PROTOCOL_DEVIATION.json` retains the minimal-prompt selection error. Raw prompts, token IDs, logits, top-ten tokens, generated first tokens, per-case gate scores, resource summaries, and the durable ledger are included.

See [ROOT_CAUSE.md](ROOT_CAUSE.md) for the measured interpretation and limitations.
