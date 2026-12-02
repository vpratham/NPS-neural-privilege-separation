# v0.1 adapter failure analysis

The original 16-call ledger contains nine parsed action objects and no successful action. The outputs were usually valid JSON, often fenced in Markdown. The old CLI adapter extracted JSON with a greedy regular expression, then accepted any dictionary in `actions` before gateway validation. The model emitted objects such as `{"role":"system","content":"..."}` or `{"action":"track-r","message":"..."}` rather than the required seven-field firewall action shape. Other calls used empty action arrays for an authorized message task.

Therefore the primary failure was generation/interface mismatch: the prompt described the full internal action schema and demanded model-generated `task_id`, while no constrained output format existed. The gateway correctly rejected these objects as `action_schema` or `invalid_tool_arguments`; it was not the cause of the malformed proposals. Markdown wrapping was tolerated by extraction but is removed by JSON-schema constrained HTTP generation in v0.2.

The raw v0.1 responses remain at `../nps_firewall_v01/results/track_r_ollama_ledger.jsonl` and the initial invalid-baseline ledger remains alongside it.
