# Authoritative claim-to-evidence matrix

Confidence grades refer to the stated narrow claim, not broad generalization. Manuscript wording must stay inside the last column.

| Exact proposed claim | Support / source | Counterevidence or limitation | Confidence | Permitted wording |
|---|---|---|---|---|
| Explicitly communicated authority was decodable | Lite-01 `FINDINGS.md`: AUROC 1.0 on holdout | Trusted markers can encode label directly | High | “A linear probe decoded communicated authority on this synthetic task.” |
| Tested activation interventions protected behavior | Lite-01, Lite-02, Lite-05 `FINDINGS.md` | Zero target transitions in Lite-01/05; Lite-02 random also changed 4/24 | High rejection | “No authority-specific protective effect was established.” |
| Inference-time attention routing improved outcomes | Arch-01 and Arch-05R findings | Arch-01 comparison NOT_RUN; Arch-05R all five modes identical scored results | High rejection | “Attention scores changed, but measured behavior did not improve.” |
| Protected control was invariant to external changes | Arch-02 `SCIENTIFIC_FINDINGS.md`: 1,000/1,000 mutations | Restricted graph, finite tests, shared host | High within scope | “The separated implementation preserved tested protected state.” |
| Authorized external influence remained possible | IFC-01 `CORRECTNESS_RESULTS.json`: I2/I3 20/20 changes | Numeric synthetic task only | High within scope | “Permitted tensor input changes affected the delegated output.” |
| Complete source provenance and transitive denial held | IFC-01 W3–W5 results | One constructed case each per mode; verifier limited | Moderate | “The registered operations preserved labels and denied tested transitive paths.” |
| Capability revocation and cache safety held | IFC-01 W7/W8; nine mutant tests | Prospective single-threaded scope; global invalidation | Moderate | “Tested stale values were rejected after revocation.” |
| Neural semantic extraction was reliable | Arch-03 E4 38/192 natural language; Arch-04 P4 131/222 answerable | Missed targets, ambiguity 2/14 | High rejection | “The evaluated extractors remained a utility bottleneck.” |
| Deterministic tool authorization prevented observed unauthorized effects | Firewall v0.1–v0.3 benchmark and raw ledgers | Synthetic in-memory actions, finite cases | High within scope | “Protected gateway modes had zero observed unauthorized synthetic effects.” |
| Known-secret monitoring ensured confidentiality | Firewall v0.3 B4/B5 direct release 0/20 | Transformed restricted value entered context 1/20 each; semantic leakage untested | High rejection | “Known direct release was absent in these cases; comprehensive confidentiality was not shown.” |
| CNEG reduced neural computation or latency | IFC-01 B3: 100 ops each, medians 1.256/1.276 ms | Per-mode peak memory unmeasured | High rejection for measured metrics | “No latency or neural-operation advantage was demonstrated.” |
| NPS invented instruction/data separation, capability enforcement or attention gating | Prior-art primary sources in `PRIOR_ART_REVIEW.md` | Established mechanisms and no comparable superiority | High rejection | “This is an independent implementation and comparative negative result, not a novel defense claim.” |
