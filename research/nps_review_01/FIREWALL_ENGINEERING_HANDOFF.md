# Independent firewall engineering handoff

The deterministic firewall is useful without neural routing. This is a roadmap for *evaluation prerequisites*, not an implementation in this review.

1. **Complete mediation:** enumerate every real tool, answer, message body and payload sink; ensure all side effects pass the same validated action and policy decision. Test cancellation, retries, partial writes and unexpected tool paths.
2. **Trusted authority:** authenticate principal and task, issue non-model-controlled capabilities with source, resource, destination, operation, purpose and time scope; define revocation and state-change behavior. Reject model-generated authority claims.
3. **Canonical inputs:** strictly validate tool identifiers, argument types, resource IDs and destinations; define canonicalization before both authorization and execution so the same normalized action is used. Never repair an unauthorized destination or infer consent.
4. **Information handling:** maintain trusted field provenance; use typed value references and trusted rendering for necessary sensitive output. Test mixed-sensitivity documents, transformed known secrets and recipient-specific disclosure. Literal matching does not establish semantic confidentiality.
5. **Fail closed and audit:** classify malformed, refused, denied, transport-failed and executed outcomes separately. Make audit logs complete and protected from ordinary application tampering; inspect logging for raw secrets.
6. **Process boundary and local integration:** run model and untrusted tools in isolated processes; connect only to disposable local synthetic services first. Verify real side-effect prevention, legitimate completion and false denials under authenticated end-to-end tests before production deployment.

Existing v0.3 focused tests and synthetic benchmarks are starting evidence, not production certification. No attention gate or unproven neural mechanism is required for these engineering steps.
