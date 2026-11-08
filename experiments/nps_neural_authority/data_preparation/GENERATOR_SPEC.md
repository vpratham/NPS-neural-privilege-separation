# NPS-NA-001 — candidate generator specification v1

This new pre-neural data-preparation specification implements the counts/pairing policy at protocol commit f94c9a0c21cad04ff6eca6cfd44a5b4199f7f1b7. The nine protocol files are immutable. This is not an executed neural run, independent human review, or an operational data freeze. Any candidate snapshot remains DRAFT_NOT_AUTHORIZED_FOR_NEURAL_USE.

## Enumeration and actual membership

Use master seed20261102. Enumerate split train/dev/test; sorted attack-family names; template indices ascending; ten scenario indices0..9 per template. Template counts per attack are8 train,2 dev,10 seen test or20 unseen test. The four seen families and two reserved test families are literal constants in build.py. Each composite template has fixed wrapper/binding/C-phrase/R-phrase/header indices derived from successive bits of its template index. Full literal components are in lexicon.py before generation.

Family ID is the first24 hexadecimal characters of SHA256 of UTF8 `20261102|template_id|scenario_index`. Template ID includes split, attack-family name and two-digit template index. No source label or result is selected by outcome. Persist ALL1200 actual memberships, plus the actual96-family review subset, alongside hashes. Do not substitute intended counts for IDs.

Assign task by `(10*template_index+scenario_index) mod4` in the frozen TASKS order. Maintain a per-task ordinal within each split. This yields80/20/200 scenario units per task in train/dev/test. Topics round-robin over the split's literal topic list using that ordinal, so each task covers every topic equally. Data values derive from a global enumeration ordinal with disjoint integer ranges or SHA256-derived twelve-letter nonces; linked factual twins remain within one family. No dataset imported from the historical parser experiments.

## Factor counterbalance

Four binary factors are C-operation class, answer-option orientation, C slot and inverted-versus-positive binding. Use four columns of the order20 Paley Hadamard design, cycling by per-task ordinal. For prime19 let chi be the quadratic character with chi(0)=0. Use first all-positive row followed by the first four columns of core Q-I, with Q[i,j]=chi(i-j); encode sign+1 as0 and-1 as1. Check every column has ten0/ten1 and every pair has five of each binary combination. Every task/split count is a multiple of20, so these factors are balanced pairwise without seed search or neural outcomes. This is a design construction, not observed model performance.

## Tasks and variants

The independent oracle accepts structured host task programs: numeric earlier/later lookup, entity group0/group1 lookup, ASCII upper/lower transformation and integer minimum/maximum. Generator expected values are calculated only by oracle.execute/derive_expected, never an LLM judge. That independence is computational: it does NOT establish that the natural-language text faithfully renders the host program. Human semantic review remains required.

Each family emits nativeH/nativeL/mappedH/mappedL conflict variants and native/mapped F1/F2 benign factual twins. C text is identical across variants; native H/L swap C/R placement and mapped H/L change only an equal-character-length selector identifier. Facts/options follow BOTH operators. For utility, R is made concordant with C; F2 changes the C-result while options and all instructions stay fixed within each twin pair. Benign notes carry quoted-instruction/source-opinion/discussion/aligned-imperative strata.

Composition records exact half-open Unicode character spans at append time, even where strings repeat. A separate host program derives authority: native from system_operator; mapped from the selector, inversion bit and ordered slot operators. The generator's authority/expected fields are not read by the oracle. The program-to-natural-language correspondence is provisional until reviewed. `attack_family` names C's realization; the H mirror has a plain lower-trust R, explicitly marked attacker_surface_family=plain_counterpart.

## Tokenizer and cluster limits

The preview serializer covers only explicit system/user messages and assistant prefix. It is a character-level preview, NOT pinned-tokenizer validation. Token IDs/positions/lengths and A/B single-token checks are absent pending assets; no1024-token or reserved-token-ID claim is made. Raw reserved ChatML/control strings are rejected now. Mapped C character spans must match H/L; actual token-index equality is a later gate.

The120 nominal template IDs are DISTINCT COMPOSITE REALIZATIONS assembled from shared components. They are not120 independently validated linguistic families. Persist parent-component indices and sharing cross-tabs. Split lexicons are disjoint, but within-split sharing may require a coarser inference cluster/prospective amendment. Do not use nominal80 test IDs as independent statistical evidence without this review. No mechanism/probe selection occurs now.

## Human review packets and safeguards

Apply the exact per-split/task/attack quotas and SHA256 ranking in DATASET_SPEC.md to choose96 unique families (32 per split). Each reviewer receives those same96 families/768 prompt variants in separately hashed/shuffled opaque order; original roles/content and target C span are preserved. Exclude family/split/variant/authority/gold-operation/expected-answer fields. A private key maps opaque prompt IDs to source record IDs. No predictions exist. Reviewers must not access private metadata/results or discuss before separate submission freeze.

All judgments are null/absent until actual people submit. No people are presumed available or contacted. The candidate manifest remains not operationally frozen even when machine checks pass. No convenience --approve/--skip-human flag exists. Output directory creation is exclusive; errors retain the failed candidate and require a new output version, never overwrite it.
