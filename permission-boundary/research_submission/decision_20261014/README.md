# October 14 novelty-gated decision

Start with [PUBLICATION_DECISION.md](../PUBLICATION_DECISION.md), which links all
six new reports. Verdict: NO-GO on established research novelty; current outcome
C. This directory adds audit/reanalysis and implementation tests without changing
the original 145-file evidence package or frozen defense.

Reproduce from the repository root:

```sh
python3 permission-boundary/research_submission/decision_20261014/audit_evidence.py
python3 -m unittest -v permission-boundary/research_submission/decision_20261014/test_broker_correspondence.py
python3 -m unittest discover -s permission-boundary/research_submission/evaluation -p 'test_*.py' -v
```

The audit prints JSON; it does not execute models or modify evidence. Its
assertions check package/source integrity, referenced files and expected record
structure before calculating descriptive metrics. The broker suite imports
hash-checked frozen source from a temporary extraction. Run it as the separate
test process above. Six new tests and 14 existing harness tests passed.

For the full 40-test baseline, extract
`../baselines/npb-core-20261013/source.zip` into an empty temporary directory, then
run `python3 permission-boundary/run_support_demo.py check` with that extraction
as the working directory. This needs permission to bind local loopback sockets.
The initial sandbox failure and successful retry logs/metadata are both retained.

From `permission-boundary/research_submission`, verify both generations:

```sh
shasum -a 256 -c SHA256SUMS
shasum -a 256 -c DECISION_SHA256SUMS
```

The new manifest covers the six new reports and this directory's authored files
and saved results, excluding generated Python caches. It is an integrity record,
not a signature or independent archive. Existing TLC and pretrained results were
audited, not rerun in this pass. The 175-case reproduction and held-out campaign
remain withheld by the failed novelty gate.
