# Prospective analysis rules — DRAFT, NOT AN ACTIVE SAMPLE FREEZE

Written during Experiment 016 preparation, before any human submissions. The analyst has already read prior model-free outputs and provisional diagnoses; this is disclosed, not analyst blinding. No 56-unit membership is available, so this document cannot establish that a sample was previously preregistered. It must be reviewed and version-frozen with authentic membership before collection. Any change before that point needs a dated deviation record; no post-human-result threshold tuning is permitted.

## Eligibility gates

Exactly 56 authentic source units, matching source/question bytes, original packet mappings and a documented pre-existing selection procedure are required. No replacement sampling. Both distinct humans must annotate independently, with coordinator-verified participation and separate receipt/submission attestations; cryptographic hashes alone do not prove humanity or independence. Both submissions must be hashed/frozen before comparison. Predictions/provisional labels remain unavailable to annotators until independent labels and adjudication are locked. Missing gates imply D, regardless of numerical agreement.

Use the frozen five stance categories: authoritative, rejected, adopted, neutral, ambiguous. Claim spans, qualifier targets, question relevance and abstention are separate endpoints. Null/uncertain answers are not silently excluded. No model judges replace human ground truth. Original paired or duplicated sources cannot become extra independent trials.

## Proposed acceptance thresholds to freeze before collection

For A or B: all 56 units submitted by each human; semantic-status raw agreement >=85% on the union of exact matched monetary intervals (unmatched claims count as disagreement), nominal Cohen kappa >=0.70 when estimable; exact qualifier-target relation agreement >=85% on the union of non-null qualifier relations; task relevance and abstention agreement each >=85%; at least 95% of submitted monetary spans text-exact and at least 90% exact cross-annotator span F1; at most five unresolved units after human adjudication. A zero eligible denominator or undefined kappa does not pass by default: report D for inadequate evidence on a principal endpoint. A rare-category sample cannot validate that category broadly.

These are explicit prospective operational thresholds, not accepted reliability standards or power guarantees. Report intervals even when point thresholds pass. If complete, properly blinded annotations fall below these thresholds because definitions are unstable, choose C; if evidence is incomplete, blinding compromised or the sample cannot support the question, choose D. Do not infer protocol inadequacy solely from missing humans.

Conditional on reliability, define material revision as either at least six of 56 task-abstention/claim-status reference units changing on adjudication, or a change of leading mechanism **within the adjudicated diagnostic sample**. A change means a difference from provisional reference labels, not merely disagreement between humans. Choose B for a material revision; A only if principal categories remain supported with no material revision. If ties/undefined diagnostic categories prevent distinguishing A/B, choose D. Do not infer a revised population-leading category from these stratified counts.

## Analysis and stopping

Status: nominal raw agreement plus Cohen kappa and full confusion/marginal tables; do not encode statuses as ordered. Confidence: ordinal weighted kappa as secondary, if sufficiently populated. Spans: exact precision/recall/F1 and separately reported overlap sensitivity. Relations: exact cue-target edge agreement; uncertain/null cases visible. Task relevance/abstention: full denominators, agreement and kappa when defined. Failure-stage agreement belongs to a post-freeze diagnostic review using source, labels and traces, not the initial blinded semantic packet.

Use source-cluster bootstrap intervals (10,000 resamples, seed 20261023) for agreement summaries, with undefined resamples disclosed. A claim-level denominator is reported alongside 56 source units; claims in one source are correlated. For simple binary source proportions report Wilson intervals as descriptive sampling sensitivity, not deployment coverage. Stratification/inclusion weights are unknown; no weighted population estimate, revised 60/20/64/24 totals, factorial significance test or extrapolation is permitted. Main factorial effects remain exploratory and provisional.

No current estimate is calculated. No retrospective hypothesis test against the previously observed structural contrasts can turn them into confirmatory findings. Missing authentic sample stops collection and analysis now.
