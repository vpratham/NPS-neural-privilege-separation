# NPS Permission Boundary

Workstream for host-controlled model permissions. It enforces document read permissions and includes a provider-independent capability gate for per-instance read, disclosure and action-proposal grants. Action proposals still require a trusted broker; the current local Q&A API remains free-form and is not protected by the quote-only gate. It does not contain the anomaly detector or claim to stop instructions in readable evidence.

The staged research, data, hardware, measurement, and proof plan is [`NPB_PLAN.md`](NPB_PLAN.md).

The runnable support-assistant application is [`npb_core/`](npb_core/README.md):
per-instance profiles, host-rendered source references, an authenticated API, and
brokered local ticket creation after confirmation. Its primary execution path is
Colab CLI; it also runs locally without a GPU. Start with that guide for the
end-to-end demo. Neural masking experiments remain in `neural_state_firewall/`.

## Run

Install the pinned optional runtime dependencies and follow [`neural_state_firewall/DOCUMENT_QA.md`](neural_state_firewall/DOCUMENT_QA.md) for the authenticated local document-Q&A pilot. The core claim, supported model/runtime versions, limitations, and reproducible permission tests are in [`READ_PERMISSIONS.md`](neural_state_firewall/READ_PERMISSIONS.md).

Run the package tests with:

```sh
python -m unittest discover -s neural_state_firewall/tests -v
```

This workstream has no prompt-injection classifier or neural anomaly monitor.
Generated text is untrusted. The new support demo mediates ticket effects through
its host-authorized broker; the older Q&A pilot remains a separate experiment.
