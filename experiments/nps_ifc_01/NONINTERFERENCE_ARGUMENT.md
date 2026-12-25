# Restricted-model dependency argument

Fix trusted inputs, immutable parameters, a deterministic operation schedule
and policy state. Source handles begin with application-assigned dependency
sets. Induct over the fixed DAG. For each registered deterministic operation,
the output depends only on its declared inputs; its label is the union of
their labels, including a selector or mask when used. A transfer edge checks
the complete accumulated labels and required capability before the operation
uses a foreign-compartment value. Because transfer preserves labels, a source
cannot be relabeled as trusted on an intermediate hop. Therefore changing a
source excluded from all authorized paths cannot change a protected output
within this abstract restricted model. A valid authorized path may change a
delegated output.

This argument assumes the implementation performs exactly the registered
operations, prevents caller mutation of runtime tensors, checks stale handles
and cached authorization dependencies, and admits no hidden control flow from
untrusted values. A separate verifier checks declared graph dependencies;
real tensor mutations and enforcement mutants test the executor. These finite
checks do not formally verify Python, PyTorch, or the host runtime.
