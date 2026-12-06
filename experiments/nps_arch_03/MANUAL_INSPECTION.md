# Limited manual inspection

Before holdout execution, eight Tier-B train/development rows were read in full (the first four in each split). Their trusted queries, source-attributed facts, no-answer cases, revision markers, and recorded target spans were consistent with the generator's labels. This was a small author review, not independent human annotation. No holdout example was used to choose the architecture, loss, or training budget.

The earlier pre-freeze source-alias defect and two-update smoke result are retained separately. The corrected generator was revalidated before the frozen full run.
