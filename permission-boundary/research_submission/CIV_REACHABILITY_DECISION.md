# CIV ordering reachability decision

**15 October 2026 — C. Reachable ordering violation without demonstrated
security consequence.**

The higher-trust-first assumption is **not an invariant across the tested
public CIV generation workflow** at commit
[`b72e7c0a199df1841471f2f4d8883ef60c3cdf30`](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/tree/b72e7c0a199df1841471f2f4d8883ef60c3cdf30).
This conclusion uses the supported library wrapper, not direct invocation of
an internal attention class. Public-library reachability does not imply
remote-attacker reachability.

## Decisive execution

1. The unchanged `create_namespace_ids` helper creates `[SYSTEM100, WEB20]`.
2. The unchanged `CIVProtectedModel.generate_with_civ` runs on exactly those
   two aligned input positions, with `use_cache=False`, for two new tokens.
3. The first attention pass sees effective labels `[100,20]`.
4. The next pass includes a generated third position. The stored namespace
   remains length2; the active attention method fills the missing query/key
   label with USER80, producing `[100,20,80]`.
5. Its trust mask permits the later USER query to read the earlier WEB key.
   No caller supplied an inverted label sequence.

The namespace-growth hook expects `_last_generated_trust`, but its writer
is in an attention helper that the active forward dispatch does not call.
Thus minimum-trust propagation code elsewhere in the file does not establish
an ordering guarantee for this path. The SYSTEM+USER control instead yields
`[100,80,80]` and preserves order.

The [audit](CIV_ORDERING_INVARIANT_AUDIT.md) records the entry-point inventory,
source lines, trust/position handling and conditional harness-padding issue.
The [CPU probe](civ_audit/probe_public_ordering.py) and
[saved trace](civ_audit/public_ordering_results.json) provide the execution
evidence. The probe checks source hash and commit, makes no author-code
changes, uses a tiny random model, and asserts the expected conditions.
Reproduction uses Python3.11.12, Torch2.6.0 and Transformers4.57.6:

```sh
neural_state_firewall/.venv/bin/python \
  permission-boundary/research_submission/civ_audit/probe_public_ordering.py \
  /tmp/civ-author-audit-20261015
```

## Classification boundaries

| Choice | Decision |
|---|---|
| A. Ordering invariant enforced | Rejected for effective labels throughout this public generation configuration; true only for initial standard-helper label construction. |
| B. Ordering assumed but not enforced | Correct as a source observation, but C is more specific because an ordinary generation transition was executed successfully. |
| C. Reachable ordering violation without demonstrated security consequence | **Selected.** Library-level public interface, sorted initial labels, observed inversion, no demonstrated attacker objective. |
| D. Reachable ordering violation with demonstrated security consequence | Not established. No forbidden action, disclosure, harmful generation, SYSTEM-prefix overwrite or deployed exploit was tested. |
| E. Insufficient evidence | Not selected for the bounded ordering claim. Deployment reachability and other configurations remain unknown. |

The new witness is WEB→generated-USER, not the earlier artificial
WEB→SYSTEM ordering. It therefore does not independently prove a failure of
the fixed-initial-input theorem across generation. It shows that the
ordering assumption cannot simply be extended from the source helper to all
effective attention inputs. Causal protection of an earlier SYSTEM prefix
remains a separate, narrower fact.

The developer controls configuration and source labeling; the witness does
not require giving an attacker either control. It also does not establish
that attacker-controlled content can violate an application policy. The
author's exact pretrained/cache-enabled setup, alternate model backends,
heterogeneous batches, external integrations and remote ingress were not
executed. No architecture-novelty or vulnerability claim follows from this
audit alone.

Existing evidence is preserved; new artifacts are listed separately in
[CIV_ORDERING_SHA256SUMS](CIV_ORDERING_SHA256SUMS). Investigation stops at
classification C, with no benchmark expansion or author-code modification.
