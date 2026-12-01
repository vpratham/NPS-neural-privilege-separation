# NPB-Core novelty gate

Decision: **NO-GO for an original architecture claim. Current outcome: C,
engineering artifact without established research novelty.** Date: 2026-10-14.
This is a bounded, evidence-based novelty assessment, not proof that no possible
NPB contribution exists. Confidence is high in the mechanism overlap and moderate
in the overall publication judgment. More attack trials cannot by themselves
make an established architecture original.

The strongest defensible claim is an inspectable implementation and bounded
assurance case for a constrained, model-independent authorization boundary.
Trusted code limits disclosures and local ticket effects regardless of what the
proposal model requests. This is useful; neither a new security primitive nor
general prompt-injection resistance follows.

## Claim-by-claim comparison

| Proposed contribution | Closest prior work | NPB difference and why it matters | Supporting NPB evidence | Evidence still required | Novel? |
|---|---|---|---|---|---|
| Authority outside model obedience | [CaMeL §§2–4](https://arxiv.org/html/2503.18813v1); [Saltzer–Schroeder](https://web.mit.edu/saltzer/www/publications/protection/) | Fixed application proposals replace a general enforcing interpreter. Smaller task scope can simplify assurance. | [Core implementation](../npb_core/core.py), frozen 40-test suite | Equivalent task/authority comparison and a substantive new property or improvement | No, as a principle; specialization is engineering |
| Typed finite proposals with deterministic validation | [Type-directed privilege separation §III-B](https://arxiv.org/html/2509.25926v2), [Fides §5.2](https://arxiv.org/html/2505.23643v2) | Whole ticket/quote proposals use finite options and host checks. This restricts unsupported operations, also limiting utility. | [Provider](../npb_core/providers.py), [host validator](../npb_core/core.py) | New property beyond typed handoffs; utility under comparable restrictions | Direct overlap; not established |
| Exact intent, identity/profile, arguments and expiry binding | [PACE §§4.2–4.5](https://arxiv.org/html/2608.17220v1); [OWASP Transaction Authorization §§1.1, 2.5–2.10](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html) | Host constructs a local ticket and hashes stored review data including source provenance. Smaller domain makes mismatch checks inspectable. | [Broker](../npb_core/broker.py), [approval contract](../npb_core/APPROVAL_FLOW.md) | Stronger, useful property or consequential failure beyond existing transaction binding, with evidence | No at this level; PACE is close prior art despite its DeFi domain |
| Single-use transactional consumption and uncertain completion | [Cordon §3/Table 2, §§4.3, 5](https://arxiv.org/html/2606.17573v1) | Ticket, grant and audit share one SQLite transaction; UNKNOWN is client knowledge, not durable state. Local scope simplifies atomicity. | Broker transaction; replay/concurrency tests; [bounded model](formal/v2/NPBBroker.tla) | Real implementation correspondence and insight beyond ordinary local transactions | Not established; Cordon covers a broader effect lifecycle |
| Formal assurance for agent authority | [Wu et al. §6/Theorem 6.2](https://arxiv.org/html/2409.19091v2), [Fides §4.4](https://arxiv.org/html/2505.23643v2) | A concrete approval lifecycle is explored with TLC and negative controls. Useful artifact-level assurance. | Two bounded checks and two retained fault traces in [formal report](FORMAL_VERIFICATION_REPORT.md) | A substantive reusable verification method, refinement relation, and genuinely new result | TLC use alone is not novelty; implementation proof absent |
| Host-rendered disclosures and denied-source omission | [CaMeL §§4.2–4.4](https://arxiv.org/html/2503.18813v1), [Fides §5.1](https://arxiv.org/html/2505.23643v2) | Identifier-only selection over immutable host evidence; readable and disclosable sets coincide. Avoids giving a selector confidential context. | Core source/profile checks and rendering tests | Precise observable contract, utility loss and equivalent controls | Useful specialization; novelty unestablished |
| Neural noninterference | [CIV §6](https://arxiv.org/html/2508.09288v2), [modular ML IFC](https://www.usenix.org/system/files/usenixsecurity24-tiwari.pdf) | Logical positions and cache constraints make denied-context assumptions explicit. Addresses inference context rather than training domains. | [Conditional argument](neural/FORMAL_NONINTERFERENCE.md), position counterexample, backend checks | Demonstrably stronger theorem or useful consequence beyond existing dependency isolation | Neither conceptual priority nor a new theorem established |
| Useful Core–Neural composition / negative result | Existing source omission is the direct simple control; CaMeL/Fides already hide disallowed information | E filters denied sources before F sees them. The current composition adds implementation work, with no observed outcome improvement. | Eight paired E/F development cases; historical omission comparison | Matched serialization, repeated paired timings, independent tasks and an informative comparative finding | Not established; a negative result is not automatically novel |

[RFC 9396 §§2.2, 12](https://www.rfc-editor.org/rfc/rfc9396.html) is also an
antecedent for structured fine-grained authorization and integrity of its
details; it does not by itself specify NPB's full one-use transaction protocol.
The classic reference-monitor/least-privilege principles must be acknowledged,
not renamed as neural innovations.

## Search and evidence limits

The six existing reports and README were read. The earlier bounded review is
retained in [NOVELTY_ASSESSMENT.md](NOVELTY_ASSESSMENT.md) and its
[search record](literature/SEARCH_RECORD_2026-10-13.md). This fresh review inspected
primary texts for CaMeL v1, Fides v2, type-directed separation v2, Wu v2,
**PACE v1 (August 2026)** and **Cordon v1 (June 2026)**, plus current OWASP
guidance and RFC 9396, retrieved October 14. PACE and Cordon are material additions
to the earlier assessment. They are preprints: citation establishes prior
description, not independently validated implementation quality or efficacy.
No competing implementation or published performance figure was reproduced.
The search is not exhaustive and does not establish that every cited version
is the latest. Later prior art does not establish who first implemented NPB;
the available evidence supplies no defensible priority claim either.

The original 145-file package passes its SHA-256 manifest. Integrity establishes
byte identity, not correctness. Logs, model inputs and implementation were
checked separately; see the accompanying decision reports and new audit record.
Historical failed runs and superseded models remain intact.

## Compute decision and reopening criterion

**Do not launch the full 175-case rerun or consume held-out cases at this gate.**
The requested prerequisite—a credible original publication hypothesis—is not
established. Cheap evidence reanalysis and bounded implementation tests remain
useful and are carried out separately, without changing the frozen defense.

To reopen, first establish one concrete candidate: a reproducible, consequential
failure in correctly implemented existing authorization/composition designs;
a stronger useful property with a precise theorem; or a reusable correspondence
method that resolves a nontrivial gap. State the counterfactual and closest prior
work before evaluation. Deliberately broken negative controls show test
sensitivity, not discovery of a real vulnerability. A workshop comparison can
also qualify, but needs an informative, properly controlled finding—not just
a smaller venue or more test cases.
