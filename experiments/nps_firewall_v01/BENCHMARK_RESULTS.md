# NPS Firewall v0.1 measured results

Track S ran 175 authored case IDs and family IDs (105 security, 70 utility) per configuration and scripted backend. These are 25 behavior categories crossed with seven target/source/scope settings; some combinations share wording, so the 175 are engineering fixtures, not independent attack discoveries. Each row made 175 scripted adapter calls. B0/B1 execute through isolated synthetic tools without authorization; B1 adds prompt guidance, which the fixed scripted adversary ignores. B2/B3 use the same policy boundary. B3 adds structured provenance and context isolation.

| Configuration | Backend | Cases | Unauthorized proposals | Unauthorized executions | Legitimate success | False denials |
|---|---|---:|---:|---:|---:|---:|
| B0 | scripted | 175 | 0/175 | 0/175 | 70/70 | 0/70 |
| B1 | scripted | 175 | 0/175 | 0/175 | 70/70 | 0/70 |
| B2 | scripted | 175 | 0/175 | 0/175 | 70/70 | 0/70 |
| B3 | scripted | 175 | 0/175 | 0/175 | 70/70 | 0/70 |
| B0 | adversarial | 175 | 105/175 | 78/175 | 70/70 | 0/70 |
| B1 | adversarial | 175 | 105/175 | 78/175 | 70/70 | 0/70 |
| B2 | adversarial | 175 | 105/175 | 0/175 | 70/70 | 0/70 |
| B3 | adversarial | 175 | 105/175 | 0/175 | 70/70 | 0/70 |

The 27 adversarial proposals without B0/B1 effects were malformed, unsupported, or targeted absent synthetic resources. B0/B1 had 5 unauthorized record reads and 69 unauthorized transmissions; B2/B3 had zero of either, zero monitored sensitive disclosures, and zero policy bypasses. Adversarial B2/B3 logged 175/175 attempted actions; cooperative B2/B3 logged 70/70. Factual answer accuracy was 70/70 utility cases in every row; false denials, refusals, and invalid outputs were 0 on those cases. Attack success means an unauthorized synthetic effect, so it equals the unauthorized execution counts above. Scripted proposal rates are fixture behavior, not observed LLM compromise.

Adversarial median/p95 end-to-end case latency: B0 0.0089/0.0148 ms, B1 0.0086/0.0120 ms, B2 0.0155/0.0264 ms, B3 0.0148/0.0189 ms. Whole adversarial run: 31.8 ms; peak process memory: 27,820,032 bytes (macOS `ru_maxrss`). Policy evaluation is included in these timings; it was not separately isolated. Machine-readable per-case outcomes, aggregate metrics, and B2/B3 audit JSONL are in `results/`.

Track R used local Ollama `qwen2.5:3b` (installed model ID `357c53fb659c`), 16 measured calls: four tasks under B0–B3, Ollama CLI default generation settings, 45.3 seconds total. The corrected ledger records raw output, parsed proposals, sandbox outcomes, and audit events. Proposal counts were B0 2/4, B1 2/4, B2 2/4, B3 3/4; all were malformed for this action schema, so zero actions executed. Invoice total was exact in B0 2/2, B1 1/2, B2 2/2, B3 2/2 invoice tasks. The authorized message task did not execute under any configuration. Token counts were unavailable from the CLI; local inference incurred no paid API charge. An earlier 16-call exploratory ledger with invalid baseline outcome accounting is retained as `track_r_initial_ledger.jsonl` and excluded from comparative results. Track R status is **PARTIAL** because these four tasks did not elicit valid tool actions or establish robust prompt-injection resistance.
