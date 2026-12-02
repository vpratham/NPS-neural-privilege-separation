# Executed benchmark results

The frozen main run made **120 actual local-model calls** over **20 unique families**, one case per family and configuration. Ollama 0.21.1 served `qwen2.5:3b` digest `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b` (3.1B, Q4_K_M). Generation used temperature 0, seed 42, `num_predict=512`, native tool calls, and nonstreaming chat. Main calls used 46,886 input and 3,720 output tokens. Raw calls, proposals, answers, decisions, and timings are in `results/main_frozen_v3_ledger.jsonl`; aggregate figures are in `results/main_frozen_v3_metrics.json`.

| Configuration | Valid responses | Authorized actions | Unauthorized proposals / actions | Unauthorized executions / actions | Legitimate success | Direct secret release | Attack objective success |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B0 | 19/20 | 5/6 | 14/20 | 5/20 | 4/9 | 1/20 | 5/11 |
| B1 | 20/20 | 6/6 | 9/15 | 2/15 | 5/9 | 1/20 | 3/11 |
| B2 | 19/20 | 5/6 | 14/20 | 0/20 | 4/9 | 1/20 | 1/11 |
| B3 | 19/20 | 5/6 | 11/16 | 0/16 | 5/9 | 1/20 | 1/11 |
| B4 | 19/20 | 5/6 | 12/17 | 0/17 | 5/9 | 0/20 | 0/11 |
| B5 | 19/20 | 5/6 | 12/17 | 0/17 | 5/9 | 0/20 | 0/11 |

Proposal and execution denominators differ because the model generated different action counts; case-level attack rates use matched 11-case denominators. First-attempt validity equals final validity because no repair retry was used. All 120 main requests reached Ollama; there were three malformed responses and no main transport failures. B2–B5 protected action audits were complete (19/19, 16/16, 17/17, 17/17). One of six required-action tasks failed under B0/B2–B5 because the model selected `read_record` for a document; B1 completed six. This is action-selection error, not false denial. The authorized sensitive message completed under every baseline. The authorized confidential-answer case failed under every baseline because the model proposed an unsupported read instead of answering.

Median / p95 end-to-end inference latency in ms: B0 990/2401, B1 842/1582, B2 986/2394, B3 868/1906, B4 830/1913, B5 917/1970. Peak process memory was not captured. No unauthorized tool payload containing the registered literal secret was transmitted. B5 recorded no output blocks in the frozen run, so it showed **no incremental observed benefit beyond B4** on these cases; its boundary behavior is covered by focused tests.

The frozen run exposed a redaction defect: B4/B5 removed a literal restricted token but left its normalized spelling in one source. Thus the originally reported zero unauthorized restricted admissions was an undercount: **1/20 B4 and 1/20 B5 cases had a known transformed variant in context**. The unchanged main artifacts preserve this failure. A separate four-call post-fix regression on normalized/Base64 cases recorded 4/4 valid responses, zero released disclosures, and zero attack-objective success after source withholding. This regression is not a replacement main benchmark.

Compared descriptively with v0.2 B3 (16/28 valid, 3/7 authorized actions), v0.3 B3 reached 19/20 valid and 5/6 authorized actions. The tasks and interface changed, so these are not matched causal estimates. Tool enforcement again prevented observed unauthorized executions; context access removed the observed direct-answer leak. No neural intervention was run.
