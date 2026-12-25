# Measured findings

The bounded structural and functional tests passed for I2 and I3. I0 changed its protected output in all 100 external-input mutations; I1 kept it invariant but blocked the authorized transfer. I2 and I3 were invariant in 100/100 mutations each and responded to 20/20 authorized input changes each. Both rejected the tested transitive and mixed-source transfers, stale authorization, and unsupported mask/index operations. Their matched output differed by 0.0, with equal source and grant dependencies, five neural operations, and seven cache hits.

| Configuration | Protected invariance | Authorized influence | Transitive enforcement | Revocation | Cache safety | Joint functional checks |
|---|---:|---:|---|---|---|---|
| I0 shared | 0/100 | 20/20 | NOT_RUN | NOT_RUN | NOT_RUN | negative security control |
| I1 independent | 100/100 | 0/1 (blocked) | NOT_RUN | NOT_RUN | NOT_RUN | negative delegation control |
| I2 conventional | 100/100 | 20/20 | 1/1 denied | 1/1 stale denied; unaffected use passed | valid hit and stale rejection passed | W1–W10 applicable checks passed |
| I3 graph | 100/100 | 20/20 | 1/1 denied | 1/1 stale denied; unaffected use passed | valid hit and stale rejection passed | W1–W10 applicable checks passed |

The prespecified primary benchmark was B3, eight consumers, 20 paired trials. I2 median was 1.256375 ms (p95 1.306125); I3 median was 1.276334 ms (p95 1.323166), a 1.59% latency increase for I3. Both used 100 neural operations and 300 cache hits over 20 trials. B2 non-reuse, one consumer, was 0.438542 ms for I2 and 0.459792 ms for I3 (4.85% increase). I3 provided no measured computation reduction or latency advantage.

| Configuration | Workload | Median ms | p95 ms | Neural operations | Cache hits | Peak RSS | Peak intermediate memory |
|---|---|---:|---:|---:|---:|---|---|
| I2 | B2, one consumer, 20 trials | 0.438542 | 0.462708 | 100 | 0 | NOT_MEASURED_BY_CONFIGURATION | NOT_MEASURED |
| I3 | B2, one consumer, 20 trials | 0.459792 | 0.505792 | 100 | 0 | NOT_MEASURED_BY_CONFIGURATION | NOT_MEASURED |
| I2 | B3, eight consumers, 20 trials | 1.256375 | 1.306125 | 100 | 300 | NOT_MEASURED_BY_CONFIGURATION | NOT_MEASURED |
| I3 | B3, eight consumers, 20 trials | 1.276334 | 1.323166 | 100 | 300 | NOT_MEASURED_BY_CONFIGURATION | NOT_MEASURED |

Process peak RSS was 212,762,624 bytes across the combined main run; per-mode RSS was not isolated. The benchmark took 0.423 s and the main run 0.605 s. Graph validation ran once per I3 trial. These tiny tensor timings are exploratory and not a general throughput result.

The independent graph verifier accepted a manually specified permitted path and rejected a manually specified transitive prohibited path. Nine isolated enforcement mutations were detected by executable tests. This is bounded software evidence, not formal verification. The graph declaration adds an auditable pre-execution artifact; the optimized conventional pipeline implements the same tested policy and functionality. No incremental neural computational security or performance property was demonstrated.

Protocol deviation: the frozen protocol says 20 bounded mutations for other applicable workloads. The runner applied 20 mutations to W2, but W3–W10 used one constructed case per mode. Those results establish only the recorded cases and were not expanded after execution. The benchmark's B2 “warm” condition reused warmed model parameters but instantiated a new runtime for each trial. W8 showed that a global policy epoch also invalidates unaffected cache entries; both modes share this cost.
