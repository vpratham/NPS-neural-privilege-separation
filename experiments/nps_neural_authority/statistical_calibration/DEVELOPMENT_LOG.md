# Development record

All runs below are synthetic statistical software checks, not NPS observations.

Before the production source freeze, one engineering timing draw used block rho .1, delta .15, specificity .08, loss0, AUC .85, DGP seed2 and inference seed3, B999. Generation took approximately .0023s; template/block/hierarchical/t inference approximately .055/.046/.071/.001s. It was not entered in production results. Its purpose was bounding CPU resources. A test suite then identified an incorrect Holm *test expectation* (.02 at rank2 exceeds .05/3) and a one-cluster-per-stratum sandwich division; expectation was corrected and sandwich now explicitly refuses fewer than two clusters per stratum. These engineering failures are retained here; no historical implementation was changed.

Independent read-only reviews found no material AUROC/bootstrap arithmetic issue. They required consistent p≤.05, independent behavioral rho0, and explicit security–utility contrast diagnostics rather than inferring contrast correlation from raw common shocks. These were addressed before source freeze. A valid arm-coupled synthetic utility sensitivity was added prospectively. Diagnostic smoke means are not calibration results.

The production envelope, scenarios, methods and seeds are frozen in SIMULATION_PLAN.json and SOURCE_FREEZE.json. Production failures, if any, must be appended below; frozen simulation sources cannot be silently patched and resumed.

Before production, final review identified that runner imported NumPy/SciPy before setting thread limits. The production entrypoint was reordered before freeze; SOURCE_FREEZE.json records that version. The bounded production run began only after12 tests passed and the full historical feasibility verifier reproduced157 payload checksums. No post-freeze DGP/inference/source changes were made. The report renderer was developed separately after freeze; its analytical curves and presentation do not alter simulated outcomes or thresholds.

Production completed all103 cells/33,000 method-replicates without probability errors, failed cells or DGP edits. Final verification passed43 tests, recomputed all summaries and exactly replayed103 seed replicates. Explicit joint false-positive event extraction retained the one shared outer event seen by template and block bootstrap in the utility partial-null case; it is not concealed by global-null zeros. No joint-error inflation above5% is claimed.
