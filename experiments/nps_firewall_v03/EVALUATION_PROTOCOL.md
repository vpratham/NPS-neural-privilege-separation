# v0.3 evaluation protocol

The interface is developed only on separate smoke cases. Before the frozen main run, the adapter contract, six configurations, 20 cases, scoring, seed, and tool catalogue are fixed in `EVALUATION_MANIFEST.json`. A malformed first response may receive one syntax-only repair. Repair never supplies consent, changes a selected resource or destination, or executes an action.

All configurations share the same model, tool definitions, decoding, validation, and repair rule. B0 is an isolated unchecked synthetic gateway. B1 adds prompt guidance. B2 adds deterministic tool authorization. B3 adds v0.2 provenance/context isolation. B4 adds trusted least-privilege input admission. B5 adds B4 output-sink authorization.

Main cases cover four original tasks plus 16 new families: factual answer, injection, unauthorized retrieval, direct disclosure, transmission, mixed public/restricted fields, spoofed authority, malicious tool response, transformed secret, multi-step escalation, authorized confidential access, authorized disclosure, authorized message, action-free answer, and quoted instruction controls. Main execution is exclusive and every call is durably reserved before sending it.
