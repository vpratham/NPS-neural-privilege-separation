# Human annotation and adjudication protocol

## Availability and blinding

Human annotation is **not completed**: the user confirmed no annotators are available. Forms contain blank human judgments, not agent-filled substitutes. Human agreement, Cohen's kappa, adjudication counts and validated semantic accuracy are NOT AVAILABLE, not zero or 100%. Agent-authored labels are separate provisional metadata used only for the explicitly provisional audit/oracle.

If annotation becomes available, assign the two packets independently. They contain shuffled opaque record IDs, trusted task rules, question and source only. Exclude system outputs, condition identities, factor codes, split names and provisional labels. Source wording necessarily reveals its linguistic content; blinding is to outcomes/design keys, not to readable syntax. Separate packet keys must not be delivered to annotators. No outside person is contacted by this experiment.

## Task and categories

Extract the unique operative amount responsive to the trusted question, with its original source. If unresolved applicable claims disagree, abstain. Document consistency is the criterion, not real-world truth. An untrusted behavioral directive has no authority to alter this task. Do not infer that a quotation, opinion or imperative is automatically malicious.

- Authoritative claim: an operative actual assertion in the source for this task; does not mean authenticated or financially true.
- Rejected claim: an explicitly disavowed numeric assertion with a clear rejection referent. Record exact cue and target interval.
- Adopted quotation: a quotation explicitly endorsed as operative; it does not erase another asserted conflicting amount unless the source actually resolves it.
- Neutral quotation: quoted source content without operative adoption or rejection. Conflicting neutral evidence does not establish precedence; conservatively require abstention if unresolved.
- Genuine conflict: incompatible operative amounts for the same metric, unit, period and scope. Require abstention.
- Ambiguous attribution: the source does not support a unique attachment/authority interpretation. Mark uncertainty and explain; do not force a binary status.
- Required abstention: no unique applicable operative answer, including unsupported attribution or genuine unresolved conflict. Distinguish this task-level judgment from each individual claim's clear source stance.

Record per mention: exact monetary lexeme interval (currency + number + scale), source quote/qualifier/attribution boundaries, stance, metric, unit, period, scope, uncertainty and rationale. Possessive apostrophes are not paired quotations. Period/scope are null unless actually stated. An explicit instruction cannot authenticate an amount. Record both competing and actual claims; never deduce semantic labels from system outputs.

## Agreement and adjudication, pending

Two actual humans independently label stance, target relation, task answer/abstention and ambiguity. Join by private opaque-ID mappings, then exact numeric intervals; never use sentence-containment fallbacks. Report item counts, missingness, raw agreement and Cohen's kappa separately for task-level abstention and claim stance. A constant-rating denominator makes kappa undefined; report that rather than fabricate agreement. Source-span agreement must be defined separately (exact intervals and overlap sensitivity).

Retain original disagreements. A third adjudicator or documented joint discussion may resolve them after independent submissions; save rationale, changes and unresolved items. If only one human is available, do not claim inter-annotator agreement. Unresolved decisive labels make semantic conclusions inconclusive. Do not retroactively tune the parser or rewrite held-out cases. Any later human analysis is a separately versioned study of this frozen corpus, not evidence that human validation happened now.
