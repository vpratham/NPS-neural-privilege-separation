# IFC-01 frozen protocol

The workload manifest was fixed before the main correctness and performance
runs. Inputs are deterministic CPU FP32 tensors with seed 17, shape (4, 64),
one PyTorch thread, and no optimizer. Numerical equivalence requires maximum
absolute difference at most 1e-6; dependency and authorization equivalence
requires exact set and decision equality. No tolerance applies to a prohibited
dependency.

W1 uses 100 distinct external mutations. Other applicable workloads use 20
bounded mutations. I0 is an intentionally shared negative control; I1 denies
all cross-compartment transfer; I2 and I3 share weights, math, capability
registry and cache semantics. I2 coordinates the operations imperatively;
I3 validates and executes an explicit DAG. Both may reuse the same computed
intermediate and cached values. The primary performance comparison is B3 with
eight consumers, 20 repetitions and three warmups. Benchmark order alternates
I2/I3. B1, B2 and B4 are secondary. Every workload and warmup is ledgered.

Structural pass requires every mandatory denial/invariance check and every
applicable M1–M9 mutant detected by an observed test failure. Functional pass
requires all unambiguous authorized numerical and influence controls. An
incremental claim requires equivalent I2/I3 security and functionality, plus
at least a 20% primary median latency, neural-op or measured intermediate
memory improvement; non-reuse median latency degradation may not exceed 10%.
The budget is 10,000 workload executions and 30 benchmark minutes. These are
engineering gates, not universal security guarantees.
