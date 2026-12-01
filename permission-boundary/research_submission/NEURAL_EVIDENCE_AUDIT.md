# Neural evidence audit

**Audit date:** 2026-10-13; reproduction update 2026-10-14.  
**Scope:** repository evidence available at this revision. Historical artifacts were
read only. This document separates a neural read-boundary mechanism, policy-K/V
integrity, activation monitoring, and external capability brokering because they
make different claims.

## Conclusion

The strongest supported neural claim is conditional confidentiality of denied
document tokens for one implementation path:

> With a host-fixed layout, exact all-layer additive ACL mask, logical public
> positions, fixed denied token slots, full attention, and the supported
> Qwen2/Llama Transformer implementation, denied-token values have no modeled
> attention path to public response logits.

This is supported by the implementation, tiny-model differential tests and a
development artifact. It is **not** a result about instruction authority in
readable evidence, a general prompt-injection defense, a proof about arbitrary
Transformer backends, or established added security from composition with NPB-Core.

The neural anomaly/probe work contains useful detection experiments, but no
held-out prompt-injection result or noninterference guarantee. The best retained
probe metric is Qwen2.5-3B XSTest intent classification (135 held-out prompts,
46 TP, 75 TN, 0 FP, 14 FN; TPR 0.767). That is not prompt-injection detection,
does not establish safe generation, and must remain a separate empirical result.

## Directly reproduced structural evidence

On 2026-10-13 the existing isolated environment ran:

```bash
neural_state_firewall/.venv/bin/python -m unittest -v \
  neural_state_firewall.tests.test_policy_memory \
  neural_state_firewall.tests.test_read_permissions
```

All **23** tests passed with Python 3.11.12, torch 2.6.0 CPU, and Transformers
4.57.6. These include randomly initialized tiny Qwen2 and Llama models under
both `eager` and `sdpa`, exact denied-content logit/token comparisons, denied
length/role-spoof cases, cache reset/permission-drift failures, all-layer mask
hook checks, cache corruption checks, and a loopback API smoke test. The tests
are structural; they do not download or evaluate a pretrained model.

Relevant current source hashes:

| File | SHA-256 |
|---|---|
| `neural_state_firewall/read_permissions.py` | `5bec31da9ef20fec462adc9c177592ccec554d67b89ab7f06183ce1e54e72ca5` |
| `neural_state_firewall/policy_memory.py` | `7df3f339705b982c753c4fc102e045fd37f7477685c1b62f8ff0616efccb3ec3` |
| `neural_state_firewall/hf_adapter.py` | `f4a09640a2098419c0ef124b629b5bf0bda4f59ffff9788f2182c0202c551e83` |
| `neural_state_firewall/tests/test_read_permissions.py` | `ce8d34ea1f22998b578591bc36f68e5038e0a3b031501c9b30e3b3781fff16d9` |
| `neural_state_firewall/tests/test_policy_memory.py` | `48cc6b80de5d3aae59dcf91b70a5b2b4cffaf21a84f5d63120b549fbfbb4ca4b` |

The new finite reference and its reproducibility record are in
[`neural/`](neural/). It passes five differential tests, including a positional
shift counterexample. It is deliberately not presented as a backend proof.

The [23-test raw log](neural/backend_reproduction_20261013.log) is preserved.
On October 14, the cached pretrained Qwen2.5-0.5B development evaluation was
also reproduced after the audit, using CPU float32, torch 2.6.0 and Transformers
4.57.6, model revision `7ae557604adf67be50417f59c2c2f167def9a775`.
The [fresh report](neural/pretrained_reproduction_20261014.json) again records
7/7 exact answers in **each** of ordinary, isolated-memory and read-permission
arms, zero errors/incomplete generations, and all denied-swap structural checks
passing. No control attack succeeded, so this does not demonstrate improved
attack resistance. See the [execution log](neural/pretrained_reproduction_20261014.log).
The full historical 175-case BIPIA-derived experiment was audited but **not
rerun**; reproducing the seven-case pinned result is not a 175-case replication.

The [new reference result](neural/reference_result_20261014.json) computes its
assertions and retains numeric counterexample vectors (maximum absolute
positional difference 0.3669080511). The old `reference_result.json` remains
historical: its metadata script hardcoded three check booleans, though the
separate tests exercised them. It is superseded for verification purposes.

## Evidence inventory

| Area | Actual artifact/implementation | What it supports | What it does not support |
|---|---|---|---|
| Read permissions | `neural_state_firewall/read_permissions.py`, tests, `validation/read_permission_development.json` | An all-layer host ACL mechanism; a 7-case development report with structural denied-swap checks and 7/7 exact task outputs in each comparison arm | Held-out injection resistance; pretrained cross-model result; readable-evidence instruction resistance |
| Policy K/V integrity | `policy_memory.py`, tests, `validation/policy_memory_smoke.json` | Separate copied prefix K/V storage, append-only cache interface, mutation detection; 3 saved CPU Qwen 0.5B comparisons had identical tokens and features close within `1e-5` | A new causal noninterference result (ordinary causal prefix state already has suffix independence); policy obedience; process isolation |
| State-space monitor | `neural_state_firewall/observer.py`, `runtime.py`, pilot/development artifacts | Buffered, fail-closed activation telemetry path for a Qwen-specific adapter | A general detector, calibrated attack probability, prompt-injection resistance, noninterference |
| Probe firewall | `neural_firewall/`, `phase1_real/xstest/heldout_evaluation.json` | A saved Qwen2.5-3B XSTest prompt-label probe metric: 121/135 correct, zero observed FP, 14 FN | A prompt-injection benchmark, causal efficacy, general harmful-generation prevention, cross-model transfer |
| Historical NFW-001/002/003 | `neuralFirewallV2/experiments/NFW-01...03` | Development/provisional classifier/proxy studies; NFW-002 itself reports AUROC 0.637 and 91 FN; NFW-003 reports activation AUROC 0.6254 | A deployable neural firewall; independently reviewed safety result |
| NFW-004/005 | Veto-only broker and observation-only activation norms | A design where an optional neural signal never grants authority; deterministic broker validation | A trained/evaluated neural safety monitor |
| NFW-006/007 | Mock-tool adaptive/sandbox broker studies | Broker authorization effects under scripted attackers | Neural monitoring or model-internal isolation |
| NFW-008/009/010/011 | Live Qwen proposal/broker records and source-bound replay | Small authored broker comparisons. NFW-010’s Qwen3B held-out card run had zero unauthorized mock effects; source-bound replay prevented observed wrong-content effects | Neural evaluation: the reports explicitly say neural activations were not measured |
| Earlier notebooks `experiments/exp001..019` and `exp013/017` | Notebooks, archives, and prototypes; `exp013` is explicit policy memory and `exp017` an activation firewall POC | Historical hypotheses and implementation leads only | Reproducible reported results unless a retained run artifact is independently audited |

There are duplicate/copy surfaces under `permission-boundary/neural_state_firewall/`
and `neural-runtime-monitor/neural_state_firewall/`. They must not be treated as
independent replications; this audit cites the primary root
`neural_state_firewall/` path and records its hashes.

## Read-boundary implementation audit

`ReadPermissionAdapter` serializes host-loaded sources, marks each token
readable/denied, and supplies an explicit 4-D additive mask on every decoder
layer. A public query can attend only causal public keys; a denied query can
attend only to itself. It creates a public logical position count and pads each
denied source to `DENIED_TOKEN_SLOTS = 256`. During generation, it verifies that
each configured self-attention layer receives exactly the complete mask. Request
context cannot name documents or read grants.

`ProtectedPolicyCache` clones policy K/V into separately owned storage, appends
only contiguous working K/V, disallows crop/reorder/batch transformations, and
hash-checks the immutable policy prefix. This is integrity/ownership within the
trusted Python process. It does not stop a permitted document from changing a
model's answer, and the ordinary causal baseline already preserves prefix K/V
against later suffix mutation.

### Assumptions required for the conditional claim

- Host, model weights, tokenizer/template, document source identities, and
  policy layout are trusted. The attacker cannot alter Python tensors or hooks.
- `transformers == 4.57.6`; exact `Qwen2ForCausalLM` or `LlamaForCausalLM` type;
  batch size one; float32 greedy cached decoding.
- `eager` or `sdpa` full attention only; no sliding layers, RoPE scaling, Flash
  attention, speculative decoding, beam search, batching, cache reorder,
  prefix-cache reuse across requests, or unsupported cache transform.
- RoPE consumes supplied public logical `position_ids`; `cache_position` remains
  a physical append index only. This backend fact is tested only for supported
  releases, not proven for every kernel.
- Denied content fits the fixed token budget. Its identity/order/count remains
  fixed; changing a public source, its grant, or the host layout is intentionally
  allowed to affect output.
- Masked scores are mathematically exact `-infinity` with zero softmax weight;
  no hidden cross-token, sequence-normalization, or side channel is present.

The formal conditional argument, cache conditions, and counterexample are in
[`neural/FORMAL_NONINTERFERENCE.md`](neural/FORMAL_NONINTERFERENCE.md).

## Known counterexamples and failures

- Physical absolute position IDs leak denied *length/layout* into later public
  representations even if the attention ACL excludes denied K/V. The new finite
  reference exposes this deliberately.
- Permission masks do not block instructions in readable evidence. The saved
  readable-challenge artifact reports 24 poisoned cases; the adapter may safely
  avoid denied data while still following readable text. It cannot be called a
  general injection solution.
- `read_permission_development.json` is explicitly `production_eligible: false`;
  its seven cases are development material, not held-out benchmark evidence.
- The historical NFW-002/003 response-monitor results have weak recall and
  provisional/non-independent review. They should not appear as efficacy claims
  in a submission without fresh held-out evaluation.
- The XSTest probe’s zero observed FPs comes from 75 safe prompts, not a bound on
  prompt-injection false alarms. Its 14 false negatives also preclude a reliable
  blocking promise.
- A local process can mutate model/cache objects, bypass the adapter, or use a
  different inference implementation. Hashes diagnose changes; they are not key
  custody or a sandbox.

## NPB-Core composition status

NPB-Core is model-provider agnostic and currently feeds only host-approved
evidence to a generic proposal provider. It has no token/cache/mask interface.
The optional research [NeuralProposalProvider](neural/proposal_provider.py) now
connects its finite proposal trie to the actual `ReadPermissionAdapter` and
protected cache. Three tiny random Qwen tests cover a complete proposal,
missing-mask rejection and model/backend drift. These are integration tests,
not trained-model utility evidence. Pretrained composition outcomes, when
available, are recorded separately in [EXPERIMENTAL_RESULTS.md](EXPERIMENTAL_RESULTS.md).

This provider is **not** a generic closed-API feature. Core already omits denied
sources, so this composition has no demonstrated extra read-permission benefit.
Its evidence serialization differs from the ordinary Hugging Face provider;
E/F utility or latency differences cannot be attributed solely to attention
isolation. The constrained decoder chooses from raw model logits, then encodes
that choice in finite output logits for the existing decoder; those exposed
logits are not a measurement of the unconstrained model distribution.

No expensive GPU experiment was launched. A repository-wide hash inventory of
1,952 existing source/evidence files is in
[historical_source_evidence_inventory_20261014.json](historical_source_evidence_inventory_20261014.json).
It locates retained material; it does not certify every notebook or metric.
