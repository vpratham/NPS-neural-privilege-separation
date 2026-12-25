# NPS-FINAL-01 evidence index

Starting commit: `eb3e902`; starting tracked tree: clean. Two unrelated, pre-existing untracked Word files in `docs/` were left untouched. This package is a source-linked consolidation, not a new model experiment.

- [Machine-readable inventory](MASTER_EXPERIMENT_INVENTORY.json), [experiment summary](EXPERIMENT_SUMMARY.md), [computational accounting](COMPUTATIONAL_RESOURCE_AUDIT.md)
- [Methods audit](METHODOLOGY_AUDIT.md), [protocol deviations](PROTOCOL_DEVIATIONS.md), [reproducibility](REPRODUCIBILITY_AUDIT.md)
- [Hypotheses](HYPOTHESIS_EVIDENCE_MATRIX.md), [claim matrix](CLAIM_EVIDENCE_MATRIX.md), [security properties](SECURITY_PROPERTIES.md)
- [IFC assessment](IFC_01_FINAL_ASSESSMENT.md), [firewall engineering handoff](FIREWALL_TECHNICAL_ASSESSMENT.md)
- [Prior art](PRIOR_ART_REVIEW.md), [verified bibliography](BIBLIOGRAPHY.md), [novelty](NOVELTY_ASSESSMENT.md)
- [Manuscript draft](MANUSCRIPT.md), [publication readiness](PUBLICATION_READINESS.md), [essential gaps](REMAINING_RESEARCH_GAPS.md), [final decision](FINAL_RESEARCH_DECISION.md)
- [Source-linked ledger index](LEDGER_INDEX.json), [artifact validation](ARTIFACT_VALIDATION.json), [figure generator](build_artifacts.py), and SVG figures: [routing](FIG_ARCH05R.svg), [invariance](FIG_IFC_INVARIANCE.svg), [latency](FIG_IFC_LATENCY.svg).

Regenerate nonhistorical inventory, ledger index, figures and validation with `MPLCONFIGDIR=/private/tmp/nps_mpl python3 research/nps_final_01/build_artifacts.py`. The script reads historical artifacts only. `UNAVAILABLE` means the information was not established by the indexed source, not that the experiment never ran.
