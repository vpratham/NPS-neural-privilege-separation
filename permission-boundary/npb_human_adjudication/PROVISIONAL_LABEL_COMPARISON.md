# Adjudicated versus provisional labels — pending

No independent submissions or adjudicated reference labels exist. Provisional-label accuracy, confusion matrix, rejection/scope attachment error, relevance error, task-abstention changes, conflict changes, format changes and adoption/quotation changes are **not measurable**. Case-level change log: pending, not an empty set of confirmed changes.

The requested 56 memberships are unknown. It is not possible to determine which of the 64 rejected-but-ASSERTED cases or 24 oracle failures are represented. FROZEN_SAMPLE_MANIFEST.json uses null for these counts rather than zero. The full-corpus mechanical counts remain separate from sample human validation.

After adjudication freeze, compare each exact adjudicated mention with the frozen provisional source label. Preserve unmatched mentions and ambiguous units instead of aligning by sentence containment. Report original/provisional/adjudicated labels, exact supporting spans, status confusion and a case change log separating: (1) reference semantic error, (2) failure-stage error, (3) genuine ambiguity, (4) dataset/protocol defect, (5) previous system-output misinterpretation. Multiple codes may be necessary; never equate parser output with truth.

Unblinding to annotators and adjudicators has not occurred. The coordinating agent already inspected historical results to audit provenance; it is not itself a blinded human. The proposed procedure prevents that analyst knowledge from being represented as independent validation.
