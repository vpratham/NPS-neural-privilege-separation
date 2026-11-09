# Candidate V1 prefix audit — pre-computation methods

2026-11-09. Starting revision `6062d3609bd869162ca2a2851823b4679cf583be`.
This is a CPU artifact audit, not a neural experiment. Keep V1 and its existing
source, packets, manifests and checksums unchanged. Store new audit outputs in
`prefix_audit_v1/`. Do not use findings to tune a model or generate a replacement
corpus without a separately justified repair decision.

## Fixed measurements

Inventory all 9,600 records. Recompute reference prefixes through the exact end
of C from the saved messages. Normalization is Unicode NFKC, case folding and
whitespace collapse only: do not erase operators, roles, selectors or labels.
Record exact and normalized prefix/C-content/full-message hashes, semantic
task/operator identity, template/component lineage, regime, variant, authority,
answer letter, fact/twin links and attack realization. Utility records have H
labels by construction; keep them separate from balanced conflict probes.

Use conflict records for authority/answer associations, separately by regime
and split. Report conditional entropy, mutual information in bits and
within-sample majority purity; explicitly label these descriptive, not test
accuracy. Report utility and conflict answer balances separately. Check both
literal and semantic operator reuse: intentional shared operations are not
themselves leakage. Exact paired H/L overlap within a family is intentional.

For cross-split lexical near duplicates, tokenize normalized text with the
fixed pattern `\w+|[^\w\s]`, use sets of contiguous five-token shingles and exact
Jaccard similarity >=0.90. Compare distinct reference prefixes and target-C
strings. Report record coverage, maximum similarities and nearest witnesses;
universal policy/serialization scaffolding can inflate similarity. This is
neither a semantic plagiarism detector nor proof of independent language.

## Simple non-neural classifiers

Use categorical frequency tables only: exact prefix, normalized prefix,
template composite hash (not split-containing ID), and instruction-content
hash. Train once on train conflict rows, apply unchanged to dev/test. Unseen
keys use the training class prior, ties predict H or A (both classes remain
balanced). Report key coverage, balanced accuracy and 95% descriptive
percentile intervals from 2,000 whole dependency-component bootstrap samples,
stratified by attack family; seed 20261109. Components join whole nominal
templates sharing any exact conflict prefix, carrying every scenario/variant.
Intervals are conditional sensitivity summaries, not certified population
coverage. Also do deterministic five-fold training-only evaluation, assigning
these whole components by SHA256(component ID) modulo five. Never split a
family or identical prefix across folds. Report empty/one-class folds rather
than silently replacing them. No neural probe or word-vector model is fitted.

Add an unfitted native-role rule (C in system => H) as an explicit known
role/position confound, not evidence of an emergent representation. Do not
mistake zero transfer of a lookup table for exclusion of all lexical shortcuts.

## Dependencies and sensitivity

Save an inspectable incidence graph, not a quadratic all-pairs edge list.
Separate scenario/factual pairing, exact prefix sharing, nominal template,
literal generation parents and intended semantic operators/global invariants.
Compute both prefix-connected template components and broader components from
literal parent sharing; graph connectivity does not measure empirical error
correlation. Distinguish all prompt rows, conflict rows and one row/family/arm.

Power arithmetic uses assumed exchangeable correlations rho in
{0,0.05,0.10,0.25,0.50,1} and design effect
`1+rho*(sum(m_g^2)/N-1)`. Use paired scalar variances {0.01,0.05,0.30,1},
N=800, z=Phi^-1(0.9975), z_power=Phi^-1(0.80). Report normal-approximation
one-component 80%-power detectable effects and noninferiority sensitivity for
the unchanged 0.10/0.05 effect gates and 0.03 utility margin. These are assumed
scenarios, not estimated correlations, empirical power or joint success power.
Small cluster counts/heavy dependence may invalidate this approximation.

## Validation and stop

Test normalization, associations, group isolation, pairing and power formulas;
reproduce audit outputs exactly. Re-run existing V1 checks and software tests,
compare original files with 6062d36, check 157 historical payloads. Report all
limits. Choose RETAIN / REPAIR / AMEND ANALYSIS / BLOCKED from artifact evidence.
Do not change endpoints or thresholds, fill human forms, run inference,
download model assets or claim neural separation. Report every new file.
