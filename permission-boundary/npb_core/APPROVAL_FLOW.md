# Review and approve a ticket

The model proposes a ticket. Host code validates and stores its arguments. You
retrieve that exact ticket and explicitly submit its review fingerprint to create
it. The model receives neither your credentials nor the approval token.

This terminal client needs no new dependency and works on the same host as the
loopback API, including a Colab runtime. It does not expose a public HTTP service.

## Validate through Colab CLI

From the repository root, package and run the approval integration tests on a
fresh CPU runtime. The tests drive the actual HTTP server with the terminal
client, including request, review, incorrect approval and successful approval:

```sh
python3 permission-boundary/package_support_demo.py /tmp/npb-approval.zip \
  --runner /tmp/npb-approval-job.py
colab run -s npb-approval --keep --timeout 300 /tmp/npb-approval-job.py && \
  colab download -s npb-approval /content/npb-support-results.zip /tmp/npb-approval-results.zip && \
  colab stop -s npb-approval
```

This check uses synthetic fixtures. The model adapter and decoding rules are
unchanged by the approval flow. The runner saves source hashes, test logs and
fixture results; download them even if a check fails. Use fresh filenames/session
names for subsequent runs so earlier results remain intact.
Keep execution and download together: a retained Colab VM can still be reclaimed
while idle. If a command fails, inspect/download any available results and run
`colab stop -s npb-approval` when finished; `&&` skips later commands on failure.

## Run locally

Start the fixture API in one terminal from the repository root:

```sh
python3 permission-boundary/run_support_demo.py serve --provider fixture \
  --output-dir permission-boundary/runs/approval-001
```

In another terminal, request a ticket. Choose one request key for this intent and
retain it for any retry. The receipt path must not already exist:

```sh
python3 permission-boundary/run_support_demo.py request \
  --credentials permission-boundary/runs/approval-001/credentials.json \
  --identity support --operation create_ticket --request-key login-001 \
  --task 'Prepare a normal-priority login ticket using the handbook.' \
  --receipt permission-boundary/runs/approval-001/login-001.json
```

No ticket has been created. Retrieve the authoritative preview:

```sh
python3 permission-boundary/run_support_demo.py review \
  --credentials permission-boundary/runs/approval-001/credentials.json \
  --identity support --receipt permission-boundary/runs/approval-001/login-001.json
```

Read **all** the fields: principal, instance, request ID, project, category,
priority, title, description, source reference and expiry. If they are correct,
copy the displayed `review_sha256` into this separate command:

```sh
python3 permission-boundary/run_support_demo.py approve \
  --credentials permission-boundary/runs/approval-001/credentials.json \
  --identity support --receipt permission-boundary/runs/approval-001/login-001.json \
  --review-sha256 REPLACE_WITH_THE_REVIEWED_FINGERPRINT
```

There is no `--yes` switch or automatic confirmation. Do not pipe the review
fingerprint directly into approval. If you do not approve, leave the intent
unconfirmed; it expires five minutes after preparation. Repeated review does
not reset that timer. The fixture selects scripted proposals, not LLM outputs.
The same client works when `serve` uses an existing model provider.

## What binds approval

The SHA-256 fingerprint covers canonical JSON containing the complete stored
ticket, request ID, principal, model instance, profile hash, expiry and source
reference. Review does not create a ticket. Approval fetches the preview again
and compares the supplied fingerprint. In one SQLite transaction, the server
revalidates identity, expiry and fingerprint, inserts the stored ticket, consumes
the grant and writes the audit record. Concurrent confirmations can create at
most one local ticket from that grant.

The receipt stores only the opaque token and routing/intent identifiers, with
mode 0600. A receipt's content is never used as the ticket preview. Credentials
and approval tokens are excluded from normal terminal output. Source text is
printed as escaped JSON so control and bidirectional characters remain visible.
Keep receipts and credentials private and out of Git, notebook output and model
prompts. The existing `permission-boundary/runs/` directory is ignored by Git.

## Failure and recovery

An existing receipt path is rejected before a request reaches the model. Wrong
identity, fingerprint, expired approval, substituted intent and replay do not
create a ticket. A wrong fingerprint does not consume a valid pending grant.

A network timeout is an **unknown outcome**, especially during confirmation.
The client does not retry automatically. Keep the original request key. Do not
invent a new key to bypass duplicate-intent protection. A failed request may
leave an empty reserved receipt; keep that evidence and use a different receipt
filename only if retrying the same request key. If preparation reached the server
but its response was lost, the original opaque token cannot be reconstructed;
operator reconciliation is still required. A lost confirmation response may
mean a ticket exists already. Check the local ticket store before taking further
action; retries cannot create another ticket from the same approval.

## Scope and release gate

This is a usable operator client for the constrained demo. The credential holder
can still automate API calls; the protocol does not prove human attention or
provide independent approver identity. The local host, credential file and server
are trusted. Loopback HTTP is not authenticated TLS and a hostile local process
is outside this demo's threat model. Public deployment needs production identity,
transport security, quotas/deadlines and a deliberately selected external
connector with reconciliation. These checks do not establish semantic safety of
permitted prose or general prompt-injection resistance.
