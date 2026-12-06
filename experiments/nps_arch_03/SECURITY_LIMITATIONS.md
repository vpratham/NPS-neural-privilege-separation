# Limitations

- This experiment measures synthetic factual extraction, not security enforcement or real-world prompt-injection resistance. No protected plan, tool action, or authorization policy was changed.
- Tier B is procedurally generated natural-language variation. Its held-out templates are synthetic and narrow; no independent human annotation was obtained.
- E0 knows the declared grammar and remained perfect across both tiers. It is not a general parser, but it was not deliberately weakened on Tier B.
- Classification heads cannot learn held-out value classes from supervision alone; the comparison demonstrates an output-space limitation as well as an architectural one. All four models received identical evidence-span labels, while E1/E2 also received a value-class loss.
- Missing and ambiguous cases remain difficult for span models. A correct evidence span on answerable cases must not be reported as complete task success when no-answer handling fails.
- Source IDs are trusted application metadata. If an application assigns them incorrectly, the extractor does not repair that trust error.
- One training seed and one bounded update budget do not establish stability. Tier B E4 accuracy remains far below the preset 80% target.
- The shared models add a source-0 embedding to query tokens, while the query-conditioned models encode queries without that embedding. This small presentation difference remains a confound in attributing the Tier B difference solely to conditioning.
- The per-call ledger covers optimizer steps and holdout/counterfactual inference. Development batch forward counts are reconstructed from saved training results.
