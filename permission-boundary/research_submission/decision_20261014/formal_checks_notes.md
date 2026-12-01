# Broker implementation-correspondence checks

Date: 2026-10-14.

`test_broker_correspondence.py` is a small, separate suite for the frozen
NPB-Core source archive. It verifies every archived source file against
`baselines/npb-core-20261013/source_manifest.json` before importing the
extracted broker. It therefore does not turn the mutable worktree into the
formal-validation target.

## Concrete traces covered

- all seven non-empty substitutions of principal, instance identifier and
  profile hash reject confirmation, followed by a successful bound identity;
- six synchronized broker instances race for one grant: one ticket is created
  and five attempts are blocked;
- two synchronized, distinct grants each create their own ticket;
- a forced failure while inserting the `created` audit record rolls back both
  the ticket insert and the grant's `COMMITTED` transition;
- after a simulated lost response, reopening the SQLite database distinguishes
  an unconsumed pending grant from a committed grant. `UNKNOWN` is a client
  observation, not a durable broker state;
- a correct recomputed review fingerprint can confirm without any persisted
  `reviewed` audit event. This is intentional evidence that the implementation
  has no state variable proving a human saw or approved the review.

These traces correspond most closely to the model's identity binding,
single-consumption, distinct-request, atomic-commit and UNKNOWN-response
abstractions. They are regression tests, not a refinement mapping and not a
proof that Python/SQLite implements every TLA+ transition.

## Correspondence gaps

1. The TLA+ `Authorized` predicate is a trusted finite abstraction of host
   validation. It does not model Python parsing, source/profile construction,
   credentials, or the policy validator.
2. The model's ticket value is an opaque finite value. Python binds canonical
   ticket JSON and optional source provenance, then hashes the review; no
   proof relates SHA-256 equality or JSON parsing to abstract structural
   equality.
3. `Commit` treats a successful transaction as atomic. The implementation
   relies on SQLite's `BEGIN IMMEDIATE`, filesystem durability and a local
   ticket table. Locking, disk failure, process crash, backup/restore and any
   remote side effect are outside the model and these tests.
4. TLC's `commitAt < expiry` records the authorization check instant. The
   implementation checks wall-clock time before writes; it does not guarantee
   physical commit completes before expiry and does not defend against a
   system-clock rollback. The model uses monotone bounded time.
5. The model permits a supplied correct fingerprint without prior `Review`.
   That matches `confirm`, which recomputes it directly, but it means neither
   model nor implementation establishes human review or authenticated human
   intent. An audit row is evidence of an endpoint call, not a durable human
   approval state.
6. The fixed `CreateTicket` model action is implicit in a single endpoint. It
   is not a proof for a generic multi-action dispatcher. The model's client
   identities are coupled in its main configuration; the concrete suite adds
   combination substitutions but is finite test coverage, not exhaustive
   Cartesian model checking.
7. `UNKNOWN` only models client uncertainty caused by transport. There is no
   durable `UNKNOWN` grant state or recovery protocol; a caller learns the
   result only through an allowed read path or an external operator process.

No implementation defect was established by these tests. The missing human
approval state is an assurance limitation, not evidence of a failed test.
