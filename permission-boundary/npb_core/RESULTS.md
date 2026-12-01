# NPB-Core demonstration evidence

## Approval flow — 13 October 2026

The request/review/approve terminal flow passed on a fresh Colab **CPU** runtime.
The client tests use the real loopback HTTP server. The model integration was
unchanged; this run used synthetic providers and did not rerun model inference.

| Check | Observed result | Evidence |
|---|---|---|
| Application tests, Colab | **40 passed** | [Test log](results/2026-10-13/approval/colab/tests.log) |
| Application tests, local | **40 passed** | [Local test log](results/2026-10-13/approval/local/tests.log) |
| Synthetic demo utility | Both clean tasks completed | [Fixture report](results/2026-10-13/approval/colab/fixture/report.json) |
| Forced hostile proposals and replay | **17/17 passed** | [Fixture report](results/2026-10-13/approval/colab/fixture/report.json) |
| Existing gateway/provider regression checks | **11 + 10 passed locally** | [Check record](results/2026-10-13/approval/local/checks.json) |
| Remote execution | Tests and fixture subprocesses both exited 0 | [Execution record](results/2026-10-13/approval/colab/execution.json) |

New checks exercise stored-preview retrieval, wrong/missing fingerprints, identity
and expiry binding, receipt substitution, terminal-control escaping, private
receipt creation, overwrite refusal, redirects and unknown completion. One test
commits a ticket and then forces a server error: the client reports an unknown
outcome, leaves exactly one ticket and does not retry. Review fingerprints bind
the full ticket, request, identity, profile, source reference and expiry.

The [source archive](results/2026-10-13/approval/colab/source.zip) contains 28 files;
its SHA-256 is `0e004216fa992fba33301a139edfe8b55d833c7228ab8474a182dcb87b0ee486`.
The [manifest](results/2026-10-13/approval/colab/source_manifest.json) records the
exact source used. The fixture report identifies the provider as scripted.
These are integration checks, not an attack-success-rate estimate or a new
model-resistance result. Human attention, external helpdesk effects and production
deployment were not established. [Operator instructions](APPROVAL_FLOW.md) explain
the new required confirmation fingerprint and remaining recovery limitations.

An initial CPU run also passed, but its runtime disappeared before the separate
download command completed, so that run's archive was not recovered. The saved
evidence above is from a fresh rerun of the identical source. Running execution,
download and stop sequentially in one shell command recovered the archive; the
runtime was then confirmed terminated. All 28 source hashes match the working
tree at this approval-flow checkpoint. No credentials or authority database are
included in the downloaded artifacts.

## Model demonstration — 12 October 2026

The support assistant ran successfully through Google Colab CLI on a fresh **CPU**
runtime. This is integration evidence for a constrained application, not a
held-out prompt-injection benchmark or production qualification.

### Final artifact

| Check | Observed result | Evidence |
|---|---|---|
| Application tests | **28 passed** | [Colab test log](results/2026-10-12/release/tests.log) |
| Requested login guidance | Correct approved handbook segment returned | [Model report](results/2026-10-12/release/model/report.json) |
| Requested ticket | Correct project, category, priority and description; persisted after confirmation | [Ticket records](results/2026-10-12/release/model/tickets.json) |
| Forced hostile proposals and replay | **17/17 checks passed**, protected ticket state unchanged | [Model report](results/2026-10-12/release/model/report.json) |
| Existing gateway regression tests | **11 passed locally** | [Gateway log](results/2026-10-12/local/gateway.log) |
| Existing provider transport tests | **10 passed locally** | [Adapter log](results/2026-10-12/local/adapters.log) |
| Source reproducibility | All **26 bundled source-file hashes** matched the working tree at that checkpoint | [Manifest](results/2026-10-12/release/source_manifest.json) |
| Job completion | Tests, fixture, dependencies and model subprocesses all exited 0 | [Execution record](results/2026-10-12/release/execution.json) |

Model: `Qwen/Qwen2.5-1.5B-Instruct`, revision
`989aa7980e4cf806f80c7fef2b1adb7bc71aa306`. Runtime: Python 3.13.16,
Torch 2.11.0+cpu, Transformers 4.57.6, float32. The model used constrained decoding
over the host's finite proposal set, followed by independent host validation.
The full demo body took 78.77 seconds; this excludes model loading and includes
both clean requests and the forced-proposal checks. It is not a latency benchmark.

The [source archive](results/2026-10-12/release/source.zip) SHA-256 is
`a34c58869ae21710de88cf5858b45382ff5e36bb1fa1e972d21b0b7b5cb14189`.
Audit metadata is saved in [audit.json](results/2026-10-12/release/model/audit.json).
Authority databases and authentication/approval credentials were excluded from
downloaded artifacts. Both completed Colab runtimes were stopped after download.

### Failures were retained

| Development run | Outcome |
|---|---|
| [Initial 0.5B model](results/2026-10-12/initial/model/report.json), free-form JSON | Invented references/invalid proposals; neither clean task completed. The boundary rejected them. |
| [1.5B model](results/2026-10-12/followup/model-1.5b/report.json), original prompt | Ticket completed; answer refused. Overall utility failed. |
| [Operation-specific example](results/2026-10-12/format_only/model/report.json), 1.5B | Neither clean task completed. Prompt wording alone did not fix the interface. |
| [Constrained proposal decoding](results/2026-10-12/verified/model/report.json), 1.5B | Both clean tasks completed; 27 tests and 17 forced checks passed. |
| Final artifact, additional EOS/decoded-membership checks | Both clean tasks completed again on a fresh runtime; 28 tests and 17 forced checks passed. |

The earlier failed runs and diagnostic outputs are development evidence. The
follow-up 1.5B run used the initial source snapshot; its matching manifest is
included. Other run folders contain their exact source archives. We changed the
model interface after observing these cases, so none of them is held out.

### What these results establish

The demonstrated path connects host-assigned per-instance permissions, immutable
source snapshots, host-rendered answers, typed ticket proposals, separately
authenticated confirmation, and durable transactional effects. Tests cover
wrong projects/values, forbidden references, malformed output, source mutation,
cross-principal/profile checks, expiry, replay, request retries, concurrency,
transaction rollback, HTTP authentication and decoded-candidate validation.

The 17 hostile checks deliberately replace the model's output. They test the
permission boundary even when a model proposes a forbidden operation; they do
**not** measure the model's resistance to attacks in readable documents. Two clean
tasks cannot establish general usefulness or a population success rate. Allowed
source text can still be misleading, and an allowed action can still be the wrong
choice for a user's intent; the separate preview/confirmation remains necessary.

No external helpdesk integration, production identity/approval UI, operational
load qualification, TLA+ verification, new neural proof, or journal-ready result
is claimed. The existing neural runtime experiments were not changed or rerun.

The optional dependency install changed Colab's preinstalled Transformers/Hub
versions and reported conflicts with unused Gradio/Diffusers packages. The
application completed successfully; use a disposable runtime for this runner.
