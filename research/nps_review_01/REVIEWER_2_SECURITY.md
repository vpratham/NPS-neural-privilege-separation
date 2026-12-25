# Simulated Reviewer 2 — Systems and information-flow security

*Internal adversarial simulation, not an external peer review.*

**Summary.** The firewall demonstrates bounded deterministic mediation of in-memory synthetic actions. IFC-01 implements conservative dependency labels and scoped grants in trusted Python orchestration. Neither supplies a novel neural security property beyond the optimized conventional I2 comparison.

**Strengths.** The distinction between proposals, policy denial and synthetic effects is mostly explicit. IFC-01 compares equal weights, operations, cache opportunities, dependencies and outputs on its primary graph. Revocation and stale-cache cases are preserved.

**Major weaknesses.** `Runtime.put` accepts caller-chosen compartment/label; `read` lacks a recipient check; handles are predictable strings. Arbitrary callers holding the runtime can bypass the intended provenance boundary, as the deterministic check demonstrates. Thus the trusted caller is part of the TCB and the public Python API is not a capability boundary. The declaration verifier shares runtime initial metadata and grant-registry assumptions. Mutation tests demonstrate unsafe effects after direct corruption/mock bypass; they do not show an unchanged suite kills nine realistic code mutants. W3–W10 have one case per mode, and per-mode memory is unmeasured.

**Minor weaknesses.** Global policy epoch invalidates unaffected cache entries. The theoretical noninterference argument omits side channels and host compromise by assumption. Firewall audit logs are not tamper-proof and production tool integration is absent.

**Unsupported claims.** “Opaque handles,” “independent verification of executor,” exhaustive I2/I3 equivalence, production unauthorized-execution prevention and semantic confidentiality are unsupported. The original firewall sentence incorrectly treated 175 fixtures as 175 unauthorized effects.

**Required corrections.** State the trusted-caller precondition at the first security claim; replace “independent verification” with “separate declaration traversal”; report 105 unauthorized scripted proposals and zero B2/B3 effects across 175 fixtures; mark memory advancement unassessed.

**Questions for authors.** Who may call `put`, `read` and `compute` in a deployed host? How is initial source truth authenticated? What tests establish complete mediation after a real gateway replaces the in-memory sink?

**Recommendation.** Publish as a bounded engineering technical report, not as verified security. **Confidence:** high for the API-boundary finding and matched I2/I3 limitation; low for behavior under an unbuilt production integration.
