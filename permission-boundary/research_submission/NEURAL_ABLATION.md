# Neural ablation decision

2026-10-14: **retain NPB-Neural as an experimental ablation; use NPB-Core as the
primary architecture.** This is a recommendation based on the current evidence,
not deletion of historical code/results or proof that neural isolation can never
be useful. The frozen implementation was not changed.

## Quantified observed overhead

The existing Qwen0.5B run contains eight paired E/F cases (one observation per
case/arm). Raw inputs and reproducible calculations are in the
[audit](decision_20261014/evidence_audit.json) and
[script](decision_20261014/audit_evidence.py). All eight outcome-label sets match.
E and F each have 0/8 observed unauthorized effects/disclosures and 2/2 benign
completion under the narrow existing oracle.

| Paired statistic | Observed value |
|---|---:|
| Median per-case F/E latency ratio | 3.476× |
| Per-case ratio minimum–maximum | 3.234×–5.512× |
| Median paired F−E latency | 3.954 seconds |
| Leave-one-case-out median-ratio range | 3.452×–3.501× |
| Cases where F is slower | 8/8 |

The range and leave-one-case-out analysis quantify observed variation and
sensitivity to case selection. **They are not confidence intervals.** Eight
related development fixtures, one timing per arm, and a fixed execution order
do not identify run-to-run or population uncertainty. Bootstrapping those eight
rows as independent trials would add an unsupported assumption. A defensible
repeat-run timing CI cannot be estimated from these records. The planned
confirmatory evaluation requires a preregistered repeated, paired and
counterbalanced timing design; independent task clusters are additionally needed
for generalization across tasks.
No significance claim is made. The ratio of aggregate medians is a different
statistic and should not replace the median of the eight paired ratios above.

F changes serialization, weight/cache hashing and adapter work as well as masks;
the observed overhead is for the whole provider, not isolated attention cost.
No per-arm FLOPs, GPU cost or dollar figures were recorded. These limitations
prevent an efficiency claim beyond this measured run.

## Information-flow interpretation

The [conditional noninterference argument](neural/FORMAL_NONINTERFERENCE.md)
concerns equality of public hidden states/logits and greedy output under changes
to denied token values, with fixed public structure, all-layer exact masks,
public logical positions, trusted cache mappings and token-local layers.
It does not assert obedience to system instructions or exclude the influence
of readable adversarial evidence. The position counterexample and backend
restrictions are retained in [the neural audit](NEURAL_EVIDENCE_AUDIT.md).

In Core, denied evidence is omitted before the provider. For two inputs that
differ only in omitted data, the provider receives the same input already.
With fixed model/configuration and deterministic decoding this yields identical
outputs. Stochastic decoding yields identical output distributions if its
randomness is independent of omitted data. This gives the relevant denied-data
output independence without retaining denied tokens. The current neural composition
therefore establishes no additional needed confidentiality property over that
baseline. A system-prefix cache seal diagnoses certain in-process mutations;
it is neither a new authority boundary against a compromised host nor a proof
that generated text respects the policy. Ordinary causal prefix states already
have suffix independence under the same token-local architectural assumptions.

The [historical omission comparison](../../docs/neural_state_firewall_paper/data/drop_denied_baseline_20261003.json)
reports 175/175 matching clean permission-arm token sequences/release outcomes;
this is preserved historical evidence, not a new replication. The seven-case
pretrained reproduction's raw rows confirm 7/7 task successes in each of three
arms, including the ordinary baseline, so they do not demonstrate an added
security benefit either. All negative and failed neural results remain retained.

An independently useful future neural result would require an application where
denied representations must remain in computation and secure source omission
cannot satisfy the same task contract, plus a precise observable and controlled
comparison. No such requirement or result has been established here. Neither
the present negative finding nor renaming the mechanism establishes novelty.
