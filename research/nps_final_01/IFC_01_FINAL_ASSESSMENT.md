# IFC-01 final assessment

Starting commit `7326980`, resulting commit `eb3e902`. The `nps_ifc` package implements nine registered bounded tensor operations, runtime-owned handles, conservative information and authorization dependencies, scoped grants, prospective revocation, policy-aware caching, an imperative I2 execution and I3 graph prevalidation. It has 20,608 frozen FP32 parameters, no training, and no language understanding.

The smoke ledger contains 487 complete workloads; the main ledger contains 1,039. Both sequences are contiguous, for 1,526 recorded workloads. On the matched check, I2 and I3 had max numerical difference 0.0, equal dependencies, five neural operations and seven cache hits. Both maintained protected invariance 100/100 and authorized influence 20/20. Transitive, mixed-source, stale-handle and unsupported-operation checks passed in the recorded cases. I0 failed invariance as an unsafe control; I1 blocked authorized influence. Nine isolated mutants were observed by 24 passing focused tests.

| Primary B3, eight consumers, 20 paired trials | I2 | I3 |
|---|---:|---:|
| Median latency | 1.256375 ms | 1.276334 ms |
| p95 latency | 1.306125 ms | 1.323166 ms |
| Neural operations | 100 | 100 |
| Cache hits | 300 | 300 |
| Graph validations | 0 | 20 |

I3 is 1.59% slower by median on the frozen primary workload. B2 one-consumer non-reuse degradation was 4.85%, below the 10% cap, but no required 20% benefit was measured. Per-mode peak memory was NOT_MEASURED. The graph declaration is useful for auditability, yet the same tested restrictions and reuse are implemented by optimized conventional I2. No unique computational security property has been established. Broader workloads, side channels, compromised host code and concurrent revocation remain outside scope. The reduced W3–W10 mutation coverage is documented in `PROTOCOL_DEVIATIONS.md`.
