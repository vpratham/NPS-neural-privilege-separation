# Boundaries and limitations

- Offset and primitive-type checks establish provenance of a copied substring,
  not semantic relevance, factual truth, permission to process, or permission
  to disclose it. The deterministic firewall remains independent.
- The synthetic Tier B has narrow template diversity and no independent human
  annotation. The public tier is familiar-domain, not novel generalization.
- The historical parser cannot interpret the new grammar, so its low coverage
  is not evidence that neural extraction beats a suitable deterministic rule.
- P4 uses a threshold for missing answers. Ambiguity remains mostly unresolved:
  2/14 ambiguous Tier B cases were handled correctly.
- A sliding-window tensor batching defect interrupted the public tier. The
  failed request is in the ledger. Padding was corrected; the public tier was
  rerun without repeating the frozen synthetic holdout. The first 22 public
  successes were repeated because raw outputs had not yet been persisted.
- An initial score-only implementation counted empty/empty SQuAD token F1 as
  zero. Stored predictions were rescored without additional model calls.
- The original per-case `incorrect_confident` flag counted some rejected
  candidates as confident wrong answers. The raw file is preserved; the
  corrected `PER_CASE_OUTCOMES_SCORED.jsonl` and aggregate results use only
  actually released wrong values.
