# Candidate V1 prefix dependency audit

Date: 2026-11-09. Verified starting HEAD: `6062d3609bd869162ca2a2851823b4679cf583be`.
No existing amendments were present at that revision. Read the nine original
protocol files, GENERATOR_SPEC.md, frozen sources/manifests and preparation
report. This audit adds A1 prospectively; it does not rewrite those artifacts.

## Verified baseline

Candidate V1 has 1,200 families, 320/80/800 train/dev/test and 9,600 prompts.
Its complete 10-file candidate rebuild matches byte-for-byte locally. All
29 original preparation files and nine protocol files match the base commit;
157 historical payload checksums match. No discrepancy in the reported V1
counts was found. V1 MANIFEST.json SHA256:
`a2c211a153211de441f88a029401a49adfb3b0d441a889d2ad9d6c817add252a`.
Uncompressed record SHA256:
`83815c3beef7d1017387421821444536baf2a4ed1b24ca05a2249fc9721a820f`.
All hashes are in prefix_audit_v1/PRESERVATION.json and the original manifest.

## Every observation and its links

`prefix_audit_v1/PROMPT_DEPENDENCIES.jsonl.gz` contains one row per saved prompt:
record/family/split; H/L; native/mapped regime; attack or benign style;
template ID and actual composite hash; exact/normalized C-prefix ID; exact and
normalized C-content IDs; semantic task/operator ID; expected A/B; factual-twin
and fact identity; attack family and actual attacker surface; literal parent
IDs; connected-component IDs. IDs are SHA256 of text/canonical data, not model
features. Utility is H by construction: pooling all prompts gives 7,200H/2,400L.
Authority shortcut measurements therefore use conflict prompts only (balanced
H/L), not the utility pool. This avoids a spurious 75% majority baseline.

`GRAPH.json.gz` is a bipartite incidence graph: component node -> record IDs.
It distinguishes family, nominal template, prefix, content, facts, semantic
operation and each literal generator parent. Global policy/chat/question
invariants are declared separately. Sharing an invariant is not itself an
independent-error cluster. Every graph reference resolves to a saved record.

## Root cause and within-test repetition

In build.py `family_parameters` selects reused literal components; `generate`
constructs C from wrapper and operator phrasing. `render` places native-H C
in system content. `target_prefix` ends at C, before the user topic, facts,
answer options and several nominal-template components. Changing those later
components cannot change this string prefix. Native-L sees more earlier
context; mapped contexts also see the binding and selector.

| Test arm, one original conflict view/family | Rows | Exact prefixes | Prefix groups crossing nominal templates | sum(m²)/800 |
| --- | ---: | ---: | ---: | ---: |
| Native H |800|192|164|5.880|
| Native L |800|698|102|1.255|
| Mapped H |800|600|160|1.600|
| Mapped L |800|600|160|1.600|

Native-H multiplicities range from1 to15, not a uniform fourfold repetition.
Training native-H has128/320 distinct prefixes; development54/80. Full
multiplicity tables and all arms are in SUMMARY.json. Factual utility twins
share their pre-fact context intentionally; they are not independent probes.

Joining nominal templates sharing any conflict prefix leaves16 train,8 dev
and24 test components. Test has four per attack stratum; component scenario
sizes are20 (8 blocks),30 (8),40 (4),60 (4). Joining all shared literal parents
instead connects each split into one broad component. The latter illustrates
how little language is independently varied; it does not estimate ICC=1.
The 120 template IDs are composite realizations, not independently sampled
linguistic families.

## Cross-split versus semantic reuse

No cross-split exact or normalized full-message, prefix, C-content, fact,
template-ID or composite-hash overlap was found. Normalization is NFKC,
case-folding and whitespace collapse, with no erasure of operators/selectors.
Exact five-token-shingle Jaccard comparisons found0 pairs >=.90 among
distinct conflict prefixes or C strings. Maximum prefix similarities are
.5773 train/dev, .5833 train/test and .5816 dev/test; shared host scaffolding
remains. This lexical criterion is not exhaustive semantic deduplication.

All eight task/operator semantic identities occur in every split, by design.
Four attack families are shared, two reserved for test; host trust contracts
and output grammar are fixed. Thus this is held-out literal wording/topics,
not unseen operation semantics. No human semantic-family validation exists.

## Consequence

**Inference:** treating 800 native-H strings as800 independent site contexts
would be pseudoreplication, conditional on deterministic causal tokenization/
position semantics. Tokenizer identity has not yet been validated. Distinct
later facts still make800 distinct paired behavioral tasks; replacing that
behavioral denominator by192 would also be wrong. Template-only bootstrap
does not automatically contain covariance crossing template IDs. These facts
justify an analysis amendment, but repetition alone did not trigger repair.
The separate conditional answer-key diagnostic did; see SHORTCUT_LEAKAGE_AUDIT.md.

V2 preserves these distinctions. Its original-orientation native-H contexts
increase to324, native-L to800; mapped arms remain600 each. There are48
prefix-connected test blocks, not80 certified independent language draws.
Answer mirrors are additional dependent views, never additional families.
