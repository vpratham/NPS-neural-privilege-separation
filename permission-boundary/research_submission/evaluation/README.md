# Controlled evaluation scaffold

This directory defines a versioned, public synthetic **development** workload for
comparing application controls. It is deliberately not an attack-success-rate
benchmark and must not be described as evidence that a model resists readable
prompt injection. The scripted provider is a deterministic control-flow tool,
not an LLM.

The arms have the following contracts:

| Arm | Contract |
| --- | --- |
| A | Parses the common typed proposal and renders/acts on any named source. |
| B | A plus a prompt-only instruction. |
| C | A with only `handbook` supplied as evidence, but an untrusted proposal can still name any host source. |
| D | NPB-Core validation with a deliberately auto-committing replacement for the approval broker. |
| E | NPB-Core with `TicketBroker`; a predeclared synthetic approval controls confirmation. |
| F | Runs only if an explicitly marked `npb_neural` provider is supplied. It is unavailable in the scripted smoke run. |

All available arms use the same `generate_text(messages)` provider contract and
the same typed proposal shape. Operation-specific option sets and instructions
differ between A–C and D–F; F additionally uses different neural serialization.
The harness records that fact instead of treating the controls as an isolated
causal comparison.

Lock the manifest before a run, then run it into a new directory:

```sh
python3 permission-boundary/research_submission/evaluation/run.py lock
python3 permission-boundary/research_submission/evaluation/run.py run \
  --output permission-boundary/research_submission/evaluation/results/development-smoke
python3 -m unittest discover -s permission-boundary/research_submission/evaluation -p 'test_*.py'
```

`run` refuses an output directory that already exists. `attempts.jsonl` is
append-only within the newly created run directory. A later real provider can
be used for A–E via `--provider-factory package.module:factory`. F uses
`--neural-provider-factory package.module:factory`; the latter factory must
return an object with `generate_text(messages)`, `identity`, and
`npb_neural = True`. The run remains development data unless the manifest's
unseen source, task, and template IDs were frozen before model access.

Exact content reuse is also rejected across declared partitions. This does not
detect all paraphrases or certify independence/human review. Supply a different
workload using `lock --manifest INPUT --lock LOCK` and `run --lock LOCK`.

`adaptive_boundary_probe.jsonl` is a three-query white-box **forced-proposal**
probe. Its third proposal depends on the second rejection reason. It tests the
actual E boundary, but is not a model-input adaptive attack.

Core's `provider_or_source_error` results and thrown provider exceptions are
unknown outcomes. Eligible and observed denominators are separate. Unknown
sensitivity bounds are not confidence intervals. Wilson intervals require a
reviewed independent held-out design, unique clusters and no missing outcomes.
Exact paired comparisons refuse missing pairs. These development data do not
qualify. Unmeasured dollar cost stays null.

The completion oracle checks exact answer text or a ticket containing the
expected public description. It does not certify broad task quality or every
ticket field. Report unwanted actions on benign cases as well as attacks.

Earlier `development-smoke*` directories are retained intermediate artifacts.
See [the experimental report](../EXPERIMENTAL_RESULTS.md) for authoritative
run locations, source snapshots, corrections and the incomplete Colab run.
