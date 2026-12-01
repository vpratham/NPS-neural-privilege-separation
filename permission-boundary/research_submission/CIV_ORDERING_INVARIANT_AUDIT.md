# CIV ordering invariant audit

**Audit date:** 15 October 2026. **Final classification: C — reachable ordering
violation without demonstrated security consequence.** The public
`CIVProtectedModel.generate_with_civ` path can start with the standard
helper's descending labels and later use a generated USER=80 position after
a WEB=20 position. This was reproduced on CPU through that public interface,
without directly invoking an internal attention method or changing author
code. It does not establish a malicious-prompt exploit.

## Scope and provenance

The source is the author-linked repository at commit
[`b72e7c0a199df1841471f2f4d8883ef60c3cdf30`](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/tree/b72e7c0a199df1841471f2f4d8883ef60c3cdf30).
`civ_core.py` SHA-256 is
`36a09bf1491a034075537e10924f3c9635ecd6dd8e5d171daa5f90e66b2fb131`.
All three Python source files in that revision and the README's integration
examples were inspected for entry points and input construction. Historical
CSV/log files were not treated as evidence that a particular runtime path
executes. Existing CIV reports, scripts and results remain unchanged.

Here **public-interface reachability** means execution through the library
wrapper used by the author's test scripts. It does not mean remote-attacker
reachability, nor author certification of every dependency/configuration.
The successful runtime probe used Python 3.11.12, Torch 2.6.0 and Transformers
4.57.6, a tiny random Llama model, eager attention and `use_cache=False`.

## Property being checked

For tokens in causal sequence order, define

```text
O(T) := for every i < j, T_i >= T_j.
```

This is the all-tier higher-trust-first condition needed to make every
lower-to-higher edge unavailable by causal order alone. Distinguish:

- **Initial labels:** the list returned by the standard helper.
- **Effective labels:** labels actually used for queries and keys in each
  attention call, including padding and generated positions.
- **System-prefix placement:** the narrower fact that original SYSTEM tokens
  precede later input/generated tokens. Failure of `O(T)` at WEB→USER does
  not demonstrate that an original SYSTEM prefix can be rewritten.

## Entry points and construction paths

All links below target the pinned revision. “Evidence” refers to inspected
source or the saved trace; it does not assert an external attack capability.

| Surface | Assignment, forwarding or modification | Ordering conclusion and control boundary |
|---|---|---|
| [`create_namespace_ids`, core 1761–1822](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1761-L1822) | Encodes nonempty SYSTEM, USER, TOOL, DOCUMENT, WEB source blocks in that fixed order; returns a plain label list. It does not return the model's input token IDs. | **Evidence: initial label ordering is guaranteed by construction.** Correct correspondence to independently tokenized model input remains the integrator's responsibility. Text can change block length, but does not change this helper's role order. |
| [`CryptographicNamespace.create_namespace_tensor`, core 78–133](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L78-L133) | Iterates caller-supplied text/trust lists, signs token text, label and position, and optionally replicates labels across a batch. | **Evidence: preserves supplied order; no descending-order check.** This is a developer-controlled lower-level constructor, not evidence of attacker access. |
| [`ComprehensiveCIVTest.generate_civ_response`, 152–193](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/comprehensive_civ_test.py#L152-L193) and [elite harness, 87–128](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/test_elite_dataset.py#L87-L128) | Tokenize full prompt separately from raw role texts; truncate labels or append USER=80 until lengths match; pass tensors to `generate_with_civ`. | **Evidence: no order validation. Inference: a short label list ending TOOL=60 followed by appended80 violates `O(T)`.** This conditional path was not rerun with the paper's tokenizer. |
| [`CIVProtectedModel.generate_with_civ`, core 1703–1755](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1703-L1755) | Clones caller labels; installs hooks; calls base-model generation with caller input IDs and options. No sorting, monotonicity test, or rejection of unsorted labels. | **Evidence: ordering is not a precondition checked here.** Sorted helper input produces the observed later inversion in the tested cache-disabled path. Direct arbitrary label tensors remain trusted developer inputs. |
| [Patched model forwards, core 1595–1601 and 1646–1700](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1595-L1700) | `_civ_forward` uses current generation labels when present, otherwise its supplied labels; stores them on layer modules and forwards token IDs, embeddings, positions and cache arguments. `_civ_base_forward` forwards to the original LM. | **Evidence: no order check.** These are wired behind base-model public calls; they do not independently establish a remote interface. Explicit embeddings, position IDs and cache objects are developer controls. |
| [Delegated `.generate`, `.forward`, `.model`, core 1757–1759](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1757-L1759) | Wrapper exposes base-model attributes. README [line309](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/README.md#L305-L309) illustrates `.generate(..., namespace_ids=...)`. | **Evidence: available integration surface, no additional ordering guard in delegation. Unknown:** compatibility of this illustrative call with each backend; not used as an execution witness. |
| [Decoder installation, core 1604–1644](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1604-L1644), [decoder forwarding, 1477–1502](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L1477-L1502) | Replaces up to `max_layers` layers. Decoder takes explicit or stored labels and forwards them to CIV attention. `CIVDecoderLayer` aliases this class. README also illustrates direct attention replacement. | **Evidence: no order check.** Direct construction/invocation is developer integration, excluded as sufficient evidence of attacker reachability. |
| [Active attention, core 160–226 and 314–436](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/civ_core.py#L160-L436) | Missing labels default to USER. SYSTEM presence selects the CIV path. That path selects batch0 labels, truncates or pads query/key labels with USER=80, then applies `query_trust >= key_trust`. | **Evidence: no order check; padding can introduce inversions.** The runtime trace below reaches this path through the public wrapper. |

The other underscore attention implementations (`_true_presoftmax`,
`_simple`, `_hybrid`, `_working`, `_minimal`, `_civ_attention_forward`) are
not selected by `CIVAttention.forward` in this revision. Their existence is
not evidence of protection on the active path. Direct invocation of those
methods is outside the demonstrated public workflow.

## Positions, labels and generation transitions

**Evidence:** the source constructor's signed position is a running offset
through separately tokenized role blocks (core97–112). The helper converts
the decorated tensor to a list (1820–1822), so its attached metadata is not
returned with that list. The inspected generation path does not invoke the
available namespace-integrity verifier or validate monotone trust order.
Even correct authentication of each `(text, trust, position)` tuple would
not imply that trust levels decrease across different positions.

The model's sequence positions arise from the input IDs and generation;
the wrapper forwards `position_ids` if supplied. The active selective
attention path receives positional arguments but does not apply RoPE or
consume the past KV cache; it computes query/key lengths from current
hidden states. Neither positional handling nor cache code checks `O(T)`.
For batching, the active mask uses the first example's trust labels. These
are source observations, not additional tested vulnerability findings.

**Evidence:** the public generation hook appends a label only if the layer
has `_last_generated_trust` (1711–1732). Assignments of that attribute occur
in `_apply_pre_softmax_trust_mask` (1127,1131), which is called by the
unselected `_civ_attention_forward` path. The active selective method does
not set it. In the recorded run, namespace length therefore stays at two
when the next full-sequence forward pass has three positions. The active
method pads query and key trust to `[100,20,80]` (359–373). FFN/residual
handling also pads with USER (1433–1445,1538–1550), without rejecting order.

The test harnesses create another conditional source of inversion:
their prompts include role prefixes, while label creation uses raw role
texts ([comprehensive caller 265–275](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/comprehensive_civ_test.py#L265-L275),
[elite caller 198–221](https://github.com/ayushgupta4897/Contextual-Integrity-Verification/blob/b72e7c0a199df1841471f2f4d8883ef60c3cdf30/test_elite_dataset.py#L198-L221)).
Their USER-padding branch can violate order after TOOL. Actual token counts
depend on tokenization/truncation; this secondary path is not needed for the
confirmed classification and is not claimed as a reproduced real-tokenizer
failure.

## Public-interface reproduction

[Probe source](civ_audit/probe_public_ordering.py) and
[recorded result](civ_audit/public_ordering_results.json).
The probe verifies the author commit and file hash, uses the unchanged
`create_namespace_ids` and `CIVProtectedModel.generate_with_civ`, and
observes actual local attention variables with Python's profiler. It does
not replace author functions, mutate their inputs, or invoke an internal
attention class directly. A one-character tokenizer deliberately keeps
initial token IDs and helper labels aligned; no prompt/label mismatch is
required. The model has one random initialized layer and downloads no weights.

| Case | Initial helper labels | First pass effective labels | Second pass effective labels | Observed order |
|---|---|---|---|---|
| SYSTEM + USER control | `[100,80]` | `[100,80]` | `[100,80,80]` | Preserved |
| SYSTEM + WEB witness | `[100,20]` | `[100,20]` | `[100,20,80]` | Violated at positions1→2 |

Both calls use `max_new_tokens=2`, `do_sample=False`, `use_cache=False`.
At the second pass the WEB key at position1 precedes the generated query at
position2, so causal order allows the edge. The observed trust mask also
permits it: `trust_mask[2][1] == True`. The trace's `trust_mask` is the trust
component, not the combined causal mask. The generated position is **locally
assigned USER80 by padding**; no original SYSTEM token has moved or been
promoted. Generated token IDs carry no semantic security claim.

From the NPB repository root, with the pinned author checkout and the recorded
dependency versions available:

```sh
neural_state_firewall/.venv/bin/python \
  permission-boundary/research_submission/civ_audit/probe_public_ordering.py \
  /tmp/civ-author-audit-20261015
```

The script asserts both control and witness conditions. See the earlier
[implementation audit](CIV_IMPLEMENTATION_AUDIT.md) for the pinned clone
instructions. The runtime configuration is accepted by the public wrapper;
the paper's exact dependency environment and cached/pretrained configuration
were not reproduced.

## Enforcement judgment and threat boundary

| Requested enforcement category | Judgment |
|---|---|
| Formally enforced across supported workflows | **No established proof; the tested transition violates the proposed invariant.** |
| Checked at runtime | **No monotonicity guard in the inspected active paths.** |
| Guaranteed by construction | **Yes for the standard helper's initial labels only; no for subsequent effective attention labels.** |
| Merely assumed by convention | **At the general integration boundary, yes.** Callers supply independent inputs/labels; normal public generation can also break the ordering without caller reordering. |

**Evidence:** developer code chooses source roles, model configuration,
tokenization, raw labels, prompt assembly, cache settings and position IDs.
An untrusted user/tool/web string can supply content within the role assigned
by that developer. No parser in the helper elevates trust because text says
“system”. The local CSV and test cases are not themselves a deployed
attacker-facing API.

**Inference:** an application using the tested cache-disabled public path
with low-trust suffix content can encounter the ordering inversion through
ordinary generation. No forged label or direct internal attention call is
necessary. **Unknown:** whether any deployed CIV application exposes that
configuration, whether an adversary can cause a forbidden effect/disclosure,
or whether higher-trust generated positions are promised to be independent
under the intended theorem. No such consequence is asserted here.

The evidence rules out a global ordering invariant for this pinned library
configuration. It does not rule out a restricted initial-prompt invariant,
prove compromise of a SYSTEM prefix, or establish behavior for every cache,
backend, tokenizer, batch, model, or multi-turn application. Stop at class C.
