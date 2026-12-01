# Broker model artifacts

Use `v2/` and `verified-20261014/`, through `run_checks.py`. Read the
[formal report](../FORMAL_VERIFICATION_REPORT.md) before interpreting the logs.

Top-level `NPBBroker*`, `logs/`, `traces/` and `run_tlc.sh` are preserved initial
artifacts, superseded because model-value client identifiers did not match
string identity mapping. V2 also preserves setup/type-error logs and traces.
TLC scratch databases are not publication evidence; the specification,
configuration, tool hash, full output and counterexamples are.

`tools/tla2tools.jar` preserves the executed 4.3 MB TLA+ tool binary, revision
`210df3af8aff4f6032bf9be459d5a911d079da6d`. Its original license and dependency
notices are bundled inside the JAR. Java is external; its exact executed
version is recorded in the verified run.
