# Formal assurance and implementation correspondence

2026-10-14: **bounded model invariants and selected implementation traces are
supported; a verified implementation or complete refinement proof is not.**
No broker implementation defect was established in this pass. The frozen
defense and historical counterexamples remain unchanged.

## Verified evidence and new implementation tests

The retained [TLC manifest](formal/verified-20261014/manifest.json) and logs
contain 91,694 distinct states for the concurrent-client configuration and
20,042 for the multiple-grant configuration. Both complete without invariant
violations. The replay and identity fault variants retain their expected
counterexamples and exit code 12. Their hashes and log markers were rechecked,
not rerun with TLC in this pass. These deliberately broken models test invariant
sensitivity; they are not vulnerabilities found in the actual broker.

The 40 application tests passed again from extracted frozen source.
[Log](decision_20261014/baseline_tests_loopback.log).
Six new [correspondence tests](decision_20261014/test_broker_correspondence.py)
hash-check and extract that archive before importing its broker.
[Execution log](decision_20261014/formal_tests.log).
They cover:

- All seven nonempty combinations of principal, instance and profile substitution,
  each blocked, followed by successful consumption using the bound identity.
- Six synchronized broker instances consuming one token: one created effect,
  five blocked attempts.
- Two independent concurrent grants, each creating its own request's ticket.
- Failure at the final created-audit insert, after ticket insertion and grant
  update: both mutations roll back, and a later valid confirmation succeeds.
- Database reopen after an unprocessed request versus a committed request whose
  response is discarded: pending and committed remain distinguishable.
- A correct fingerprint without any prior review event still commits. This
  documents the absence of a human-review state; it is not an authentication
  bypass or an attacker-accessible token demonstration.

The concurrency checks explore actual schedules, not all schedules. The lost
reply test models persistence/observation; it is not a live network fault or
process-kill durability test. Existing client/server tests cover transport
handling separately. No new dependency, model inference or application edit
was required.

## Candidate abstraction map and open obligations

| Concrete state / operation | Candidate model correspondence | What remains unproved |
|---|---|---|
| SQLite grant row indexed by token hash | token, gState, identity, request, expiry | Token collision/custody assumptions; allocation/reuse and malformed inputs |
| Stored canonical ticket JSON and source reference | opaque gTicket and fingerprint tuple | Canonicalization, provenance equality and cryptographic equality vs ideal structural equality |
| Successful host validation and prepare | Authorized plus Prepare | Python parser, profiles, read/disclose validation and authentication are trusted, not modelled |
| Review endpoint and caller fingerprint | Review / BeginConfirm or ForgedConfirm | A fingerprint demonstrates matching data, not human understanding or prior endpoint execution |
| Transaction with ticket insert, grant spend and audit | Atomic Commit | Linearization across all executions, SQLite durability and failure recovery |
| Rejected confirm | Block or a stuttering transition | Audit effects abstracted; total mapping for exceptions and early validation failures absent |
| Expired review changing durable grant state | Expiry transition must be related explicitly | Model Review only accepts fresh grants; literal action-by-action correspondence does not cover this update |
| Local ticket query after reconnect | ticketForRequest / committed grant | Read isolation and recovery protocol are not modelled fully |
| Lost request or response | LoseRequest / LoseCreatedResponse, UNKNOWN reply | HTTP/client execution correspondence and all crash locations |
| Authorization-time clock read | now at Commit | Monotone model time vs real wall-clock rollback; physical commit may finish after expiry |

Action binding is implicit in a single ticket endpoint. It is not a proof for
an extensible action dispatcher. Model configurations couple the identity
components; concrete substitution tests broaden regression coverage but do not
repair that formal exploration gap.

To establish refinement, define a relation from concrete database, in-flight
operation and client state to abstract state; prove initialization; show each
concrete transition is a permitted abstract transition or stutter; and show the
observable effect/disclosure invariants transfer. Allocate ghost state for
authorization-check time and client uncertainty if needed. Treat failed
transactions, expired reviews and exceptional exits explicitly. The table above
is a proposed mapping, **not a discharged simulation argument**.

The current model idealizes trusted host validation, exact fingerprints,
atomic local commits and monotone time. Failed audits are not effectful abstract
steps. Remote service calls, credential compromise, physical storage failure,
policy revocation, token collisions, arbitrary dispatch, timing channels and
availability are outside the established claim. TLC is finite and deadlock
checking was disabled; no liveness or unbounded theorem follows.

## Assurance decision

Acceptable: “The frozen local-ticket implementation passes these regression
traces, and a separately stated finite broker abstraction satisfies its checked
invariants under two bounded configurations.”

Unacceptable: “The implementation is formally proven,” “approval proves a human
read the intent,” “remote effects are exactly once,” or “prompt injection is
impossible.” More tests can improve coverage but cannot discharge the refinement
obligations by accumulation. See [the original model report](FORMAL_VERIFICATION_REPORT.md)
and [detailed test notes](decision_20261014/formal_checks_notes.md).

Reproduce the added checks from the repository root:

```sh
python3 -m unittest -v permission-boundary/research_submission/decision_20261014/test_broker_correspondence.py
```
