# Formal broker verification report

Date: 2026-10-14. **Bounded model checking completed; implementation refinement and unbounded proof are not established.**

## Executed evidence

The authoritative specification is [formal/v2/NPBBroker.tla](formal/v2/NPBBroker.tla).
[The execution manifest](formal/verified-20261014/manifest.json) records source/tool hashes,
commands and exit codes. TLC reports version `2026.10.13.011403`, revision `210df3a`;
Java is Temurin 17.0.20.1. The tool JAR SHA-256 is
`c0d2f72abc30e92871bb16c56f6878612eccd936bf7ca5fa7e4e324200a0a5c4`.
The exact [tool JAR](formal/tools/tla2tools.jar) is retained for reproduction;
its bundled `License.txt` and dependency license notices remain inside it.

| Configuration | Bound | Result |
|---|---|---|
| [Concurrent consumption](formal/v2/NPBBrokerMC.cfg) | 2 principals, 2 instances/profiles, 3 clients including two Alice clients; 1 grant/request, 2 argument bundles; time 0..1 | 91,694 distinct states, 1,083,952 generated, depth 16; no invariant violation |
| [Multiple grants](formal/v2/NPBBrokerMultiMC.cfg) | 2 grants/requests, 2 argument bundles, 1 client; time 0..1 | 20,042 distinct states, 142,962 generated, depth 12; no invariant violation |
| [Replay fault](formal/verified-20261014/replay-counterexample.json) | Add an intentional second effect from a committed grant | `AtMostOneEffectPerGrant` violated; TLC exit 12 |
| [Identity fault](formal/verified-20261014/identity-counterexample.json) | Remove confirmation's identity-match condition | `CommittedIdentityMatches` violated; TLC exit 12 |

See the complete [main](formal/verified-20261014/main.log),
[multiple-grant](formal/verified-20261014/multi.log),
[replay](formal/verified-20261014/replay.log) and
[identity](formal/verified-20261014/identity.log) logs. TLC fingerprint collision
estimates are retained in those logs. These are finite explorations, not a
machine-checked inductive theorem for arbitrary sizes. Deadlock detection was
disabled intentionally; no availability, termination or fairness claim is made.

## Implementation correspondence

Source inspected: [broker.py](../npb_core/broker.py),
[core.py](../npb_core/core.py), [client.py](../npb_core/client.py), and the shared
[SQLite transaction helper](../../nps_gateway/store.py).

| Model element | Implementation | Assumption / abstraction |
|---|---|---|
| `Prepare`, `Authorized` | `SupportService.request` validates operation, source and enum values, then calls `TicketBroker.prepare` | Host validation is a premise; the TLA+ model does not verify Python parsing or the policy validator |
| Grant principal/instance/profile | Stored SQLite identity triple; `_pending_grant` compares every field | Authentication and credential custody are trusted; profiles are immutable snapshots |
| Fixed `CreateTicket` action | Only `confirm`'s ticket insert is exposed | Action binding is implicit in this single-action endpoint, not a generic action dispatcher |
| `gTicket`, fingerprint | Immutable canonical `ticket_json` plus review's source reference, identity, request and expiry | Each abstract ticket value stands for the whole argument/provenance bundle; hash equality is idealized as structural equality |
| `Review` / supplied fingerprint | `review` returns digest; `confirm` recomputes it | No durable “human read this” flag exists. `ForgedConfirm` allows a client to supply either the correct fingerprint or a wrong one without a prior review transition |
| Atomic `Commit` | `BEGIN IMMEDIATE`, insert ticket, spend grant and audit in one transaction; unique request IDs | SQLite serialization/atomicity is assumed, not verified internally; no remote API effect is represented |
| Concurrent clients | Interleavings of independent attempts on the same token | Competing transactions linearize at authorization/commit; the model does not simulate SQLite locks or crashes |
| Expiry | `_pending_grant` checks time before consumption | `commitAt` is the authorization-check instant, not a promise that physical commit finishes before expiry. Monotone abstract time omits wall-clock rollback |
| Replay / request uniqueness | Grant state check and unique request IDs | Tokens/requests are not recycled; persistence and collision resistance are trusted |
| `UNKNOWN` reply | Client cannot tell whether its request committed after a transport failure | `LoseRequest` has no effect; `LoseCreatedResponse` follows a committed effect. UNKNOWN is an observation, never a fourth database grant state |

Checked invariants: state types, stored host authority, at most one committed
grant per request, at most one effect per grant, authorization before expiry,
and a matching identity for each committing client. The configurations tie
principal/profile/instance identities together; independent one-field profile
and instance substitutions remain covered by application regressions rather
than an exhaustive Cartesian formal configuration.

There is no theorem connecting every Python transition to this model. In
particular, failed review/audit-only operations are abstracted, the model's
fingerprint includes a constant action tag while the endpoint fixes the action,
and argument/provenance content is opaque. These differences must be handled in
a refinement proof before saying “formally verified implementation.”

## Counterexamples and corrections

The identity negative control has a concrete four-state witness: prepare an
Alice grant; Bob supplies its correct fingerprint; the faulty commit accepts
Bob. The real implementation retains the identity checks. The replay control
deliberately removes more than one effective replay defense (including the
unique-effect guard) to make a second abstract effect possible. It is a mutation
test of the invariant, not an implementation exploit.

The initial model's configuration used model values `c1/c2/c3`, while its
identity functions compared string literals. Consequently its reported
2,300,243-state run did not exercise the intended Alice mapping. That run,
its specification and traces are preserved under [formal/](formal/), but it
is **superseded and not used as primary verification evidence**. V2 uses string
identifiers, permits supplied fingerprints without prior review, represents
UNKNOWN before and after a commit, and checks the committing identity.
The V2 setup's path error and heterogeneous-fingerprint type error logs are also
preserved. No broker implementation defect was established by these checks;
no application code was changed merely to make the model pass.

## Reproduction

Use Java 17 and the exact JAR above (a different TLC version is a new tool run):

```sh
python3 permission-boundary/research_submission/formal/run_checks.py \
  --java /absolute/path/to/java --jar /absolute/path/to/tla2tools.jar \
  --output /tmp/npb-tlc-new-run
```

The runner refuses an existing output directory, hashes the model and tool,
checks successful completion markers, and requires both expected negative
controls and their JSON traces. Four PASS lines mean the bounded checks and
negative controls behaved as specified; they do not certify the deployed system.
