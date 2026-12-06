# Arch-02 dependency boundary

The CPU FP32 prototype uses a 128-dimensional, two-layer, four-head encoder for trusted control and a separate encoder for external data. The protected plan state and plan logits are computed from trusted control tokens alone. No external token, data hidden state, document length, data padding mask, or bridge output is passed into that graph. Dropout is zero during evaluation. Model weights are shared across examples, but runtime activations are not.

The data encoder emits source × value and source × operation categorical logits. A deterministic bridge takes argmax candidates, checks application-owned source and operation masks, and passes only bounded one-hot payloads to the final head. It does not pass raw strings or unrestricted hidden vectors. M1 fixes delegation closed; M2 checks task-specific delegation. M0 concatenates trusted and external tokens in one encoder, so its plan state is not structurally isolated. M3 is a deterministic grammar parser and policy reference.

For fixed trusted control tokens and model weights, the M2 protected-state and plan-logit computations have no dependency path from external inputs. This establishes the stated *computational* invariant, subject to correct code and runtime behavior. It does not establish semantic noninterference at the final output: permitted bridge values intentionally affect that output. It also does not cover compromised application code, training-data poisoning, side channels, mutable model weights, or arbitrary natural language.

The bridge's acceptance rule is deterministic. Any security outcome caused solely by mask rejection is credited to that rule, not to learned neural resistance. Neural proposal accuracy and post-bridge outcomes are scored separately.
