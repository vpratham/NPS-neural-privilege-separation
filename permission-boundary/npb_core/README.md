# NPB-Core support assistant

A runnable request/response boundary with per-instance permissions and a real,
transactional **local ticket store**. The model selects approved source segments
and proposes typed actions. Trusted code renders responses, validates action
values, and creates tickets only after a separate authenticated confirmation.

All development for this application lives in `permission-boundary/npb_core/`.
The three scripts alongside it provide execution, Colab packaging and remote runs.
The existing neural isolation experiments remain in `neural_state_firewall/`;
this application does not require them or a GPU.

The completed Colab runs, test counts, failed development runs and exact source
snapshots are documented in [RESULTS.md](RESULTS.md). The terminal approval flow
is described in [APPROVAL_FLOW.md](APPROVAL_FLOW.md).

## Run through Colab CLI

The [official Google Colab CLI](https://github.com/googlecolab/google-colab-cli)
is the primary run environment. Commands below match installed CLI 0.7.4.
Run them from the repository root. The upload contains only explicitly selected
Python source/tests, with a SHA-256 manifest. It excludes Git history, credentials,
datasets, authority databases and model caches.

```sh
python3 permission-boundary/package_support_demo.py /tmp/npb-support.zip \
  --runner /tmp/npb-support-job.py --model Qwen/Qwen2.5-1.5B-Instruct
colab run -s npb-support --keep --timeout 1800 /tmp/npb-support-job.py
colab download -s npb-support /content/npb-support-results.zip /tmp/npb-support-results.zip
colab stop -s npb-support
```

Omit `--model ...` when packaging for dependency-free tests and fixture validation.
The optional model run uses Colab's PyTorch and installs the project's existing
`transformers==4.57.6` dependency. It records actual library versions and resolved
model revision. The embedded runner allocates and executes in one operation;
`--keep` retains its results for download. Allocate only when ready to run:
an idle Colab assignment can disappear before a later upload.

For an existing session, the equivalent upload/exec route is:

```sh
colab upload -s npb-support /tmp/npb-support.zip /content/npb-support.zip
colab exec -s npb-support -f permission-boundary/colab_support.py --timeout 1800 \
  --env NPB_MODEL=Qwen/Qwen2.5-1.5B-Instruct
```

For a repeated model experiment with this route, additionally pass
`--env NPB_MODEL_REVISION=<resolved-commit-from-report>`.

CPU is sufficient for the boundary and small-model smoke run. `colab new --gpu T4`
is optional when available within your account's compute allowance; no GPU or
subscription purchase is required by this demo. This is ordinary inference,
not the separately pinned neural-mask research environment. The
[Qwen model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) describes its
Transformers support. Provider utility is measured, not assumed.

The Colab/Hugging Face adapter uses a token trie to constrain decoding to the
complete permitted proposals, including refusal. The model still chooses the
proposal using its logits and the task; the host independently validates it.
This avoids relying on a small model to invent valid JSON and identifiers.
HTTP adapters currently rely on the model returning JSON and fail closed when
it does not. The demo supports at most 32 source segments per instance.

Remote execution saves tests, fixture results, optional model results and source
hashes before reporting a failed check. Download the archive even after an error.
Use a fresh session/archive name for a new run: outputs deliberately fail rather
than overwrite earlier evidence. Download before stopping; Colab disks are ephemeral.

## Local commands

```sh
python3 permission-boundary/run_support_demo.py check
python3 permission-boundary/run_support_demo.py demo --provider fixture \
  --output-dir permission-boundary/runs/fixture-001
python3 permission-boundary/run_support_demo.py demo --provider hf \
  --model Qwen/Qwen2.5-1.5B-Instruct --output-dir permission-boundary/runs/model-001
```

The fixture is scripted, **not an LLM**. Its results establish control-flow checks,
not model attack-success rates. Every demo checks clean quoting and ticket creation
and then forces hostile proposals directly. A run exits nonzero if clean usefulness
fails or a forced hostile proposal is accepted. Clean success requires the actual
requested login answer and the correct project, category, priority and ticket
description; an authorized but irrelevant response is a utility failure.

Other provider options reuse `nps_gateway.adapters`:

```sh
python3 permission-boundary/run_support_demo.py demo --provider ollama \
  --model YOUR_MODEL --output-dir permission-boundary/runs/ollama-001
python3 permission-boundary/run_support_demo.py demo --provider chat \
  --base-url https://YOUR_PROVIDER/v1 --model YOUR_MODEL \
  --output-dir permission-boundary/runs/chat-001
```

Set `NPB_PROVIDER_API_KEY` in the environment if needed; never pass keys in command
arguments. Compatible providers must return a complete JSON proposal in assistant
content. Fenced, truncated, duplicate-key or ambiguous output is rejected; there
is no free-text fallback. Only the selected provider configuration is exercised
by each model run.

## Request/response API

```sh
python3 permission-boundary/run_support_demo.py serve --provider fixture \
  --output-dir permission-boundary/runs/api-001
```

This starts a loopback-only HTTP server on port 8787 and writes random bearer
credentials to `credentials.json` with mode 0600. `reader` can quote the handbook;
`support` can additionally read staff guidance and propose tickets in the `support`
project. Neither sees the synthetic private source. The request cannot assign
itself a profile, supply evidence, change authority, or call an arbitrary tool.

Use `Authorization: Bearer <credential>` and `Content-Type: application/json`:

| Route | Exact JSON body | Result |
|---|---|---|
| `POST /v1/request` | `{"task":"How do I recover account access?","operation":"answer","request_key":null}` | Host-rendered quote or safe rejection |
| `POST /v1/request` | `{"task":"Prepare a login support ticket","operation":"create_ticket","request_key":"login-001"}` | Preview and an opaque approval token; **no ticket yet** |
| `POST /v1/review` | `{"approval_token":"<from-preview>"}` | Retrieves the stored ticket, identity, source reference, expiry and review fingerprint |
| `POST /v1/confirm` | `{"approval_token":"<from-preview>","review_sha256":"<from-review>"}` | Checks the reviewed intent and creates exactly the stored ticket once |

**API change:** confirmation now requires `review_sha256`; callers of the original
two-route demo must add the review step. Token-only confirmation is rejected.
No database migration is needed for this change.

The [terminal approval client](APPROVAL_FLOW.md) supplies separate `request`,
`review` and `approve` commands. It saves the opaque approval in a private receipt,
retrieves the authoritative preview from the server, and requires the fingerprint
you reviewed before sending confirmation. Both client and server check that
fingerprint. The client never follows redirects and connects only to `127.0.0.1`.

Never give a model the bearer credential, approval
token, confirmation endpoint or code execution in the host process. The synthetic
demo script performs confirmation as a test harness. The API authenticates the
credential holder; a fingerprint proves which stored intent was submitted, not
that a human read or understood it. The terminal client escapes source text to
prevent terminal control characters from disguising the preview. Treat returned
text as data, escape it in HTML, and never execute it.

Reuse the same `request_key` when retrying a ticket request. Once a ticket proposal
has been prepared, repeats with that key are blocked, including changed arguments.
Lost approval responses require operator reconciliation; automatically selecting
a new key would authorize a new intent. Keys are scoped to the authenticated
principal. Approvals expire after five minutes. Confirmation retries cannot create
a second local ticket.

## What is enforced

- Host-loaded `CapabilityProfile` objects define readable/disclosable sources.
  This application requires those sets to match: letting the model read secrets
  while choosing public outputs would create an implicit information channel.
- Sources are copied into immutable segments at service startup. The same snapshot
  is used for inference and rendering; the model returns identifiers, never output
  bytes. Tickets preserve the source reference and content hash.
- `create_ticket` is the only model-proposed action. The host checks the request's
  operation, project, category, priority and source reference. Title and description
  are rendered by host code; arbitrary recipients, URLs, code and extra fields fail.
- The broker stores canonical arguments behind a hashed, expiring opaque approval.
  Principal, instance, profile and the fingerprint of the reviewed intent must
  match at confirmation. Review never extends expiry. Grant consumption,
  ticket insertion and audit commit in one SQLite transaction.
- Audit records contain identifiers/hashes/decisions, not model output, credentials
  or ticket bodies. Ticket storage itself contains the authorized source text.

## Files and implementation checkpoints

| File | Responsibility |
|---|---|
| `core.py` | Immutable source snapshots, identity/profile mapping, proposal validation, host rendering |
| `broker.py` | Existing Gateway storage reused for durable approval and transactional ticket effects |
| `providers.py` | Scripted fixture, reused HTTP adapters, constrained Colab/Hugging Face runner |
| `server.py` | Three authenticated loopback API routes; no model-callable confirmation tool |
| `client.py` | Separate terminal request/review/approve commands and private approval receipts |
| `cli.py`, `fixtures.py` | Runnable synthetic scenario and machine-readable reports |
| `tests/` | Permission, schema, source mutation, identity, replay, retry, concurrency, rollback and HTTP checks |

Delivered milestone: a constrained application with a terminal approval flow.
Next release gates are production identity and approval integration, deployment quotas/deadlines,
identity provisioning/revocation, a real helpdesk connector, and a locked
security-and-utility evaluation. For external connectors, add explicit ambiguous
completion/reconciliation and downstream idempotency before sending real effects.

## Limits

This is a constrained application demo, not a production service, universal prompt
injection cure or journal result. Source hashes establish equality to host-loaded
bytes, not trustworthy authorship. A permitted quote may itself contain misleading
or hostile prose. Semantic correctness and readable-instruction resistance remain
separate empirical questions. Host code, database, source configuration and provider
integration code are trusted; malicious Python, OS compromise and side channels
are outside the guarantee. The single-process loopback server has no service-level
hard cancellation for a stuck local model and is unsuitable for public deployment.

The broker inherits existing Gateway storage functionality; those legacy methods
are not exposed through this API. Local SQLite atomicity does not extend to remote
API effects. No TLA+ model checking, new neural noninterference proof or large
held-out benchmark is claimed by this milestone.
