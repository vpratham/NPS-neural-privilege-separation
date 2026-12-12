# Security limits

- The C2 proxy uses a deterministic trusted-task parser and application bridge;
  its zero unauthorized proposals do not demonstrate neural resistance.
- Soft attention gating permits indirect paths and has no noninterference
  guarantee. No C3/C4/C5 behavioral inference occurred in this run.
- The frozen Arch-02 state invariance applies to its miniature synthetic
  computation graph, not Qwen or arbitrary LLM applications.
- The RoBERTa span can be semantically wrong despite valid source offsets and
  type. All documents have one application source, so source selection is weakly
  tested here.
- Synthetic authored examples lack independent human review. Counterfactual
  value edits were mechanically offset-checked, not independently annotated.
- No real external tool, secret, account or production resource was used.
