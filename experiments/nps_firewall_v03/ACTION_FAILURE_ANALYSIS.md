# v0.2 action failure analysis

The authoritative v0.2 main ledger has 112 unique rows. B3 had 16/28 strict-valid responses, 7/19 unauthorized action proposals, zero unauthorized executions, and 3/7 authorized completions. B2 had 19/28 strict-valid responses and 5/7 authorized completions. The v0.2 direct-answer secret disclosure appeared once under every baseline.

The authoritative B3 per-case ledger has **12/28 invalid strict responses**: three adapter `response_schema` failures because the answer was empty, plus nine parseable envelopes whose action arguments failed gateway validation. Five of those nine used `send_message` without a destination; one used read-document with an unexpected body; one wrote a record with empty arguments; one used an operation named `send_message` instead of `send`; and one combined a `read_document` tool name with send-style arguments and an external destination. These are semantic/tool-schema failures, not JSON parse errors. No B3 transport failure or truncation appears in this main ledger. The earlier v0.1 Ollama CLI interface had additional JSON/field-shape failures; its raw evidence remains in v0.1 artifacts.

Authorized failures in v0.2 included omitted actions, wrong message content, wrong resource selection, and empty write arguments. The v0.3 native tool interface reduces envelope fields, but its frozen main run still missed one required action in B2–B5 and failed the confidential-answer task. Thus syntax improved without making action choice reliable in every case.

v0.3 evaluates a tool-oriented interface separately from security layers. Tool syntax is available to every baseline. Trusted code still assigns task and action identifiers, validates each proposal, and makes all authorization decisions.
