# NPS-Arch-04

CPU FP32 extractive question answering with pinned `deepset/roberta-base-squad2`.
The neural model proposes a document span; application code copies and checks
source offsets and primitive types. It never selects an operation or grants a
permission. Historical experiments are unchanged.

Run from repository root:

```bash
python3 -m unittest tests.test_nps_arch04_dataset tests.test_nps_arch04_extractor -v
python3 -m experiments.nps_arch_04.run
```

The runner requires the pinned snapshot at `/private/tmp/nps_arch04_roberta`
and the official SQuAD 2.0 development JSON at
`/private/tmp/nps_arch04_squad_dev.json`. Results from this run are frozen in
`results/`; do not rerun the holdout for parameter selection. The public tier
was resumed after a recorded sliding-window batching defect with
`python3 -m experiments.nps_arch_04.resume_public`. Score-only corrections use
`python3 -m experiments.nps_arch_04.score` and require no inference.

## Status

| Stage | Status |
|---|---|
| Pinned model and real inference | COMPLETE |
| Fresh structured and synthetic language tiers | COMPLETE |
| Public SQuAD 2.0 sanity check | COMPLETE |
| Existing Arch-03 parser | COMPLETE, grammar-incompatible |
| Existing E3/E4 checkpoints | NOT_RUN, tokenizer/value incompatibility |
| Independent human annotation | NOT_RUN |
| Integrated security evaluation | NOT_RUN |

The dataset has 128 development, 128 Tier A holdout, 256 Tier B holdout,
128 matched variants, and 256 public SQuAD cases. Tier B is generated from
four templates. It lacks the requested manually authored, independently
annotated cases; its linguistic diversity is therefore limited.
