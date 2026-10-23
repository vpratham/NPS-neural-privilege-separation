# Preparation development observations

No scientific experiment, sample selection or human-label revision occurred.

The first preparation test run had nine passes and one error: the packet completeness assertion constructed `Counter(by_id)` from a dictionary, treating record objects as counts. It was corrected to `Counter(by_id.keys())`. This was an error in new audit code, not corruption of existing packet mappings. The final 11-test suite passes; new duplicate/nonfinite JSON checks account for the additional test.

The first existing integrated-application test invocation omitted its documented `PYTHONPATH=..` from the permission-boundary working directory. It failed three imports of root package nps_gateway. Re-running with that existing path setting passed all 36 tests. The failed and corrected attempts are preserved in checks.json; no source/dependency substitution was made.

The source packet and manifest mismatch was found before creating study files. An asynchronous request sought authentic pre-existing 56 memberships; no replacement sample is selected while evidence is absent. Independence is not inferred from the coordinating agent or the read-only software reviewer. Their work is an engineering check, never human annotation.
