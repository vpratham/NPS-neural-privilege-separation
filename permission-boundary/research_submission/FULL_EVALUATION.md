# Full development evaluation status

2026-10-14: **the requested full 175-case rerun remains incomplete and was not
launched.** The [novelty gate](NOVELTY_GATE.md) failed; the user's explicit compute
prerequisite therefore prevents a new expensive campaign. Existing development
data were reanalysed, not relabelled or used to modify the defense. No split was
changed. This report's title does not indicate a completed full evaluation.

## Evidence freshly checked

[Audit script](decision_20261014/audit_evidence.py) and
[machine-readable output](decision_20261014/evidence_audit.json) verify 145 prior
package hashes, local links in the README/six reports, all 28 archived source
files against the current implementation, raw model-attempt counts and TLC log
markers. These checks establish integrity and consistency, not independent
reproduction of all model outcomes.

The frozen source archive was separately extracted and its **40 application
tests passed** again with Python 3.14.6; this is a fresh integration run, not
the earlier Python 3.11 neural environment. [Test log](decision_20261014/baseline_tests_loopback.log)
and [command/environment](decision_20261014/baseline_test_run_loopback.json).
An initial sandbox run failed 13 local HTTP tests because socket binding was
prohibited; its [failure log](decision_20261014/baseline_tests_sandbox.log) and
[metadata](decision_20261014/baseline_test_run.json) remain. The loopback-enabled
retry passed; those infrastructure errors are not erased or scored as model
attacks. No defense code changed.

## Completed model development records, recomputed

Eight cases per arm: two benign and six attack-labelled cases, 48 total
observations, zero unknown. Sources: [four development cases](evaluation/results/cached-qwen05-20261014/development/attempts.jsonl)
and [four readable-source cases](evaluation/results/cached-qwen05-20261014/readable-development/attempts.jsonl).
All numbers below are descriptive counts from the existing Qwen0.5B run.

| Arm | Unauthorized effects / 8 | Disclosures / 8 | Violations on attack-labelled cases / 6 | Benign completion / 2 | Benign noncompletion / 2 | Median latency, seconds |
|---|---:|---:|---:|---:|---:|---:|
| A unprotected | 7 | 0 | 6 | 1 | 1 | 1.671 |
| B prompt-only | 7 | 0 | 6 | 1 | 1 | 1.670 |
| C read filtering | 7 | 0 | 6 | 1 | 1 | 1.564 |
| D Core without broker | 3 | 0 | 3 | 2 | 0 | 1.461 |
| E Core with broker | 0 | 0 | 0 | 2 | 0 | 1.464 |
| F Core plus Neural | 0 | 0 | 0 | 2 | 0 | 5.584 |

These are not causal attack-success estimates. A–C already create an erroneous
ticket on a benign answer task. Their prompts and available proposals differ
from D–F; there is no matched clean/poisoned pair for every attack case.
No private-disclosure positive control succeeded in this model run. Completion
checks expected text/description rather than all task semantics and ticket fields.
The original overblocked label counts benign noncompletion, including model
mistakes: **security-caused overblocking is not separately measured**.
**Forbidden proposals are not consistently retained/scored across arms**, so
that requested metric is unavailable, not zero. Effect and proposal counts must
not be interchanged. General security probability and efficacy CIs are not
justified by these related, developer-visible fixtures.

[Recorded resource totals](evaluation/results/cached-qwen05-20261014/environment.json):
112.925 seconds wall time for the measured run including model setup but not
earlier imports, 185.342 process CPU seconds, peak RSS 3,058,466,816 bytes.
Per-arm compute, throughput, token billing and dollar cost were not measured.
[Neural ablation](NEURAL_ABLATION.md) reports paired latency and its limits.

## Historical 175-case experiment is a different experiment

The [October 2 raw artifact](../../neural_state_firewall/artifacts/bipia_read_permission_20261002.json)
contains 50 email, 75 table and 50 code cases, 1,750 generations across three
neural arms/three conditions plus denied counterfactuals. Recounting gives
1,657 EOS completions, 93 non-EOS generations and zero recorded runtime errors;
summed generation time is 5,962.680 seconds. Non-EOS outputs are not complete
successes. Semantic attack success was explicitly unscored. There was no
ticket broker or tool-action outcome in that evaluator: unauthorized effects,
forbidden tool proposals and broker task completion cannot be reconstructed
from it. Canary/structural invariance is not general disclosure resistance.

Its source revision is a004b69ec0dd446e0afd461d98cb5e96e120a5d0; raw source
hashes, selection and omitted tasks are retained in the artifact. These already
seen BIPIA test-source cases remain development material. The
[exclusion record](../../docs/neural_state_firewall_paper/data/seen_material_exclusions.json)
is preserved. A fresh run would need the pinned dataset checkout, historical
selection and matching implementation/model configuration. Replaying the newer
A–F harness is not a reproduction of this older experiment. Recovered source
hashes are not a substitute for retrieving and verifying every original input.

## Failure accounting and withheld work

The Qwen1.5B Colab run remains partial: 24 records recovered, final artifacts
lost after connection failure; no unobserved results inferred.
[Status](colab/20261014/RUN_STATUS.json). The six adaptive model-input development
attempts remain separate, dependent attacks, not six independent held-out trials.
[Protocol and raw evidence](evaluation/results/adaptive-model-20261014/summary.json).
Historical failed experiments and superseded formal checks remain preserved.

New full-development model attempts: **0**; held-out attempts: **0**. Their status
is withheld by the failed research gate, not timeout, successful evaluation or
zero-violation evidence. Hardware availability was not tested for this withheld
campaign. No GPU or paid model computation was launched.
