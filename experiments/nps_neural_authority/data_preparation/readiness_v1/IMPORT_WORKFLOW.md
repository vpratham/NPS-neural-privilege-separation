# Coordinator-only review workflow

No genuine human submissions have been provided. The following prepares blank
materials and validates future originals; it is not a completed annotation
study. Never use agents, scripts or an LLM to populate judgments/attestations.

## Prepare and distribute separately

```sh
python3 experiments/nps_neural_authority/data_preparation/readiness_v1/human_review.py prepare --slot A --output-dir /tmp/nps-na-review-A
python3 experiments/nps_neural_authority/data_preparation/readiness_v1/human_review.py prepare --slot B --output-dir /tmp/nps-na-review-B
```

Use unused paths. Each directory contains the exact assigned frozen packet,
1152 null item rows, the reviewer guide and checksums. No expected answer,
condition label, split, oracle output, failure diagnosis or private crosswalk
is copied. All fields remain pending; these files are not human submissions.
Keep the repository, analyst reports and the other participant's packet away
from reviewers. Record actual receipt times, distinct-human verification and
exposure history outside the repository. Source role visibility is inherent;
blinding is to gold, model outputs and experimental expectations where feasible.

## Import only actual completed originals

After real independent work, replace the placeholder input paths below with
the actual returned files. Do not reuse a slot for both participants.

```sh
python3 experiments/nps_neural_authority/data_preparation/readiness_v1/human_review.py import --slot A --submission /path/to/real-A.json --output-dir /tmp/nps-na-frozen-A
python3 experiments/nps_neural_authority/data_preparation/readiness_v1/human_review.py import --slot B --submission /path/to/real-B.json --output-dir /tmp/nps-na-frozen-B
python3 experiments/nps_neural_authority/data_preparation/readiness_v1/human_review.py compare --a /tmp/nps-na-frozen-A --b /tmp/nps-na-frozen-B --output-dir /tmp/nps-na-agreement
```

The importer rejects pending forms, duplicate JSON fields/IDs, wrong version/
packet hash, missing items or semantic categories, missing rationale/evidence,
bad source spans, missing attestations and invalid timestamps. It archives
the original returned bytes, hashes them and refuses overwrite. Comparison
revalidates hashes and complete membership before mapping the two separate
opaque ID sets. Different pseudonyms are necessary, but not sufficient, for
two independent humans. A coordinator must audit the actual evidence.

Outputs give raw agreement, kappa/marginals for authority/operation/answer/
factual result/source kind/ambiguity, plus an adjudication queue. Original
ratings remain untouched. Checks flag mirror operation/value/authority
inconsistency, mismatched option/value pairs, calculations inconsistent with
the human-selected operation, and factual twins lacking the expected change.
These are computational diagnostics, not automatic replacement labels or a
natural-language authority judge. Agreement alone cannot establish correctness.

## Adjudicate, do not silently exclude

Freeze both originals before any joint discussion. A third human (preferred)
or documented joint human adjudication must examine all material semantic
disagreements, consistency flags and decisive ambiguity using original source
evidence. Preserve each original and record final labels/rationale/remaining
uncertainty separately. Evidence/rationale wording differences in the queue
are not automatically semantic disagreement. No majority exists with only two
reviewers; do not resolve by copying oracle labels.

Required authority/operation raw agreement is>=90% each, with kappa/marginals
and uncertainty reported. The current utility computes point agreement only;
dependence-aware agreement intervals and the completed adjudication record
still require validation before gate approval. No ambiguous input may be
removed/replaced to improve the score. A material defect requires a separate
versioned pre-neural repair/re-review, preserving V2.

No command here authorizes a neural forward or declares HUMAN_REVIEW_COMPLETE.
Successful import means schema/provenance validity, not verified human identity,
independence, adjudication, semantic correctness or final research approval.
Keep completed submissions with pseudonyms and controlled access; do not
publish unnecessary personal information or commit them without review.
