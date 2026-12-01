# Current NPB research status

Updated 2026-10-14. **The project has a reproducible narrow permission-boundary
artifact. It does not yet have a defensible general prompt-injection-resistance
claim or a submission-ready empirical result.**

## Reports

- [Formal verification](FORMAL_VERIFICATION_REPORT.md): executable TLA+, bounded checks, negative controls and implementation correspondence limits.
- [Neural evidence audit](NEURAL_EVIDENCE_AUDIT.md): historical results, reproduced evidence, supported backends and counterexamples.
- [Experimental results](EXPERIMENTAL_RESULTS.md): control-flow checks and actual model runs, with distinct denominators.
- [Novelty assessment](NOVELTY_ASSESSMENT.md): closest prior research and candidate contributions.
- [Submission readiness](SUBMISSION_READINESS.md): publication decision and remaining gates.

## Progress against the six phases

| Phase | Verified progress | Remaining obligation |
|---|---|---|
| 1. Preserve evidence | All local RESULTS links and historical source manifests checked; latest source archive reproduced 40 tests; 28 source files frozen; 75 historical evidence files copied and hashed; dependency/platform versions recorded | Repository commit/published artifact DOI is not supplied by the content-addressed freeze |
| 2. Broker verification | Faithful security abstraction with identity, immutable argument bundle, one-use consumption, expiry and UNKNOWN; two bounded TLC configurations pass; two fault variants produce retained counterexamples | Unbounded proof and machine-checked Python/SQLite refinement absent; larger/independently varying identity configurations remain |
| 3. Neural audit | Inventory of experiment families; 23 tiny-model backend tests reproduced; pinned pretrained Qwen0.5B seven-case result reproduced; failures retained | Full 175-case historical BIPIA-derived rerun and independent audit of every legacy notebook not performed |
| 4. Noninterference | Exact observable/premises, layer and generation induction, explicit cache/position assumptions; five reference tests and numeric position counterexample | Conditional mathematical argument, not a mechanized proof of Transformers/kernels; no instruction-obedience theorem |
| 5. Publication experiments | A–F runner; real neural provider; 48 completed pretrained CPU development attempts; 6 live model-input adaptive attempts; locked inputs, raw logs and 14 harness regressions | Fresh source-separated held-out evaluation, reviewed labels, a broader adaptive campaign and causally matched neural ablation remain |
| 6. Publication decision | Primary-source comparison and explicit no-go/conditional contribution decision documented | A specific new result, meaningful final evaluation and revised manuscript are needed before submission |

## Preserved baseline

[Freeze record](baselines/npb-core-20261013/freeze.json),
[test log](baselines/npb-core-20261013/tests.log),
[environment](baselines/npb-core-20261013/environment.json),
[reference audit](baselines/npb-core-20261013/reference_audit.json).

- Source archive SHA-256: `0e004216fa992fba33301a139edfe8b55d833c7228ab8474a182dcb87b0ee486`.
- Historical archive SHA-256: `adcc1af7d21715a5efe74a813f2c9d94bad9d05ba370991d000b1beaa8b7b4e9`.
- The 40 application tests were run from extracted frozen source, not inferred from a previous log.
- The earlier 17 hostile-proposal/replay checks and two legitimate application tasks remain integration evidence, not new held-out attack trials.
- Historical failures were retained. The [broader inventory](historical_source_evidence_inventory_20261014.json) hashes 1,952 existing source/evidence files in place; it is not a certificate of every reported result.

```sh
python3 permission-boundary/research_submission/freeze_baseline.py --verify \
  permission-boundary/research_submission/baselines/npb-core-20261013
```

## What the security claim actually covers

The model chooses a typed proposal. Trusted host code validates source visibility,
disclosure permission, operation and allowed values. Text is rendered from a
host-owned source snapshot. A ticket proposal only creates a pending grant;
the authenticated approver supplies the stored review fingerprint. The broker
atomically consumes that exact grant and creates the corresponding local ticket.
Model output never confers authority to change those checks.

This depends on a trusted host, authenticated identities, sound source ingestion,
complete mediation and correct policy configuration. Authorized but misleading
source text may still be rendered. A wrong yet permitted choice can still occur.
The broker does not establish model obedience, approval quality, protection
against a compromised process, or exactly-once delivery to a remote service.

The neural boundary addresses a different property: denied token values cannot
affect public states under its stated attention, position and cache semantics.
It does not prevent readable adversarial content from affecting a model. Since
Core already excludes denied evidence, adding that neural mechanism has no
demonstrated extra confidentiality benefit in the current composition.

## Corrections made during this pass

Research validation caught a client-identity modeling error, a metadata script
that hardcoded some check outcomes, and evaluation defects in arm database
isolation, denominator selection, failure accounting and split validation.
The corrected checks and old artifacts are both retained. These are research
infrastructure findings; they are not evidence of an exploited NPB-Core defect.

No application-source change was needed in this pass. Baseline security claims
remain conditional and narrow. The next useful milestone is a preregistered,
source-separated evaluation with comparable task contracts—not a larger count
of scripted invalid proposals.

The Qwen1.5B CPU Colab run lost its connection before final artifact retrieval;
24 completed records were recovered and preserved as a partial run. The
completed 48-attempt fallback uses cached Qwen0.5B on the local CPU and is
reported separately. Neither was relabeled held-out. E and F had identical
observed security/utility outcomes on the completed workload; F was slower.
