# Reproducibility — Experiment 016 blocked preparation

Baseline commit: `066f6d22742e847318a559cbdc35e638b2f1863d`. This study adds only its new directory. The working tree already contained modified .gitignore/permission-boundary README and unrelated untracked research/Core support files; none are staged by this study. Their contents are in the preservation snapshot, not copied into the experiment as dependencies. Source provenance is local frozen Git evidence; no external literature/model downloads are required.

Environment and exact original working state are in preservation_before.json. Python standard library only; CPU-only checks. No model/tokenizer/decoding/seed exists for this preparation. Future bootstrap seed 20261023 is proposed, not a current annotation run. Original packet IDs/shuffles derive from seeds 10601/10602, checked against source content rather than outcomes.

## Commands from repository root

```sh
git show --no-patch --format=fuller 066f6d2
python3 permission-boundary/npb_attachment_factorial/verify.py --local-history
python3 -m unittest discover -s permission-boundary/npb_human_adjudication/tests -v
python3 permission-boundary/npb_human_adjudication/verify.py --local-history
python3 permission-boundary/npb_human_adjudication/verify.py --require-ready
```

The first predecessor verifier verifies saved evidence without new responses; the readiness command **must exit 2** with `Frozen 56-unit membership unavailable`. Exit 0 from the normal preparation audit means consistent blocked materials, not human-study success. Neither pending envelope counts as a submitted annotator. Existing source packet identities/categories/text are checked; selected-56 identity and human independence are not verifiable.

The five existing regression suites total 95 passing tests; the new preparation suite adds 11 (106 total). The integrated application suite requires its existing documented repository-root import path:

```sh
cd permission-boundary
PYTHONPATH=.. python3 -m unittest discover -s npb_integrated/tests -v
```

An initial invocation without PYTHONPATH failed three module imports (`nps_gateway` unavailable from that working directory). The documented command passed all 36 application tests without changing any dependency or historical code. Both attempts are retained in checks.json. DEVELOPMENT_LOG.md separately records the preparation check's initial implementation error; it did not alter any experimental labels.

`checks.json` records exact fresh test commands/stdout/stderr, the read-only predecessor verification and expected readiness refusal. `audit_results.json` is reproduced by the normal preparation verifier. Both are saved evidence, not purported ratings. `SHA256SUMS` covers all new payloads except itself and CHANGED_FILES.txt; the latter lists all additions including these two files. Checksum entries are relative to this directory. Verify with the Python checker or the explicit working-directory command below.

```sh
cd permission-boundary/npb_human_adjudication
shasum -a 256 -c SHA256SUMS
```

On a clean checkout use the verifier without --local-history; the optional flag additionally checks intentionally unpublished local files. It cannot pass if those files are absent. The default still checks original packet hashes, IDs, blank fields, sources and saved scores. `verify.py` validates malformed claim/span primitives, but intentionally refuses any new human collection/import until the missing sample is recovered and a crosswalk validator is reviewed. Full submission completeness/independence/adjudication and metric correspondence are pending, not silently replaced by template checks.

## Sample search and limitations

Read predecessor FINAL_REPORT, PREREGISTRATION/addendum, dataset, annotation protocols/results, taxonomy, security and reproducibility reports; inspect generator/verification code and saved analysis/diagnostics/raw responses. `rg` over relevant .md/.py/manifest/freeze files for `56.unit`, `56 units`, `56-unit`, `frozen_subset`, `selected_units`, `sample_ids` returned only FINAL_REPORT.md:44. Tracked path inventory (`git ls-tree -r --name-only 066f6d2`) and local packet/subset/sample path scan found no matching 56-membership artifact. This does not rule out external missing evidence.

No re-execution of the 6,848-request factorial run or new semantic labels occurred. The old immutable whitespace exception in eval/DESIGN.md is preserved; no old file is in this change's whitespace check. Current checks/logs and old history hashes distinguish engineering verification from human validation. The frozen 56 sample, genuine humans, completed adjudication, agreement and case-level changes remain unavailable.
