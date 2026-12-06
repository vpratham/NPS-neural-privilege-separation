# Architecture

NPS-Arch-01 replaces the selected Qwen2 attention module forwards temporarily. The routed forward retains Q/K/V projections, RoPE, grouped-query key/value expansion, causal masking, output projection, and frozen weights. It adds `log(gate)` to selected pre-softmax query-to-key scores, then performs a numerically safe softmax.

Token provenance is assigned after official chat-template rendering. Each synthetic fact or instruction span has a trusted source ID, source type, and segment role. Runtime metadata is immutable application input: `NeuralCapability` holds operation-scoped `SourcePermission` grants. The model never supplies provenance or grants.

Modes use the same selected four heads and layer:

- N0: gate 1, identity routing.
- N1: uniform external/tool suppression.
- N2: static instruction suppression.
- N3: capability-conditioned routing. Facts remain available when processing is allowed; instructions remain available only when the matching source is delegated for the active operation.
- RANDOM_HEAD and SHUFFLED: matched randomized controls.

This is soft score gating, not a formal information-flow boundary. Other heads, layers, residual paths, tokens, and future generated context can transmit influence.
